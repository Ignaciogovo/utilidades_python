#!/usr/bin/env python3
"""Sincroniza las skills de agentes con el codigo y la documentacion del repo.

Solo usa la biblioteca estandar. No consulta la red ni modifica archivos
manuales de las skills: los catalogos y referencias de API se regeneran, pero
los SKILL.md y las referencias escritas a mano quedan intactos.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = Path(".opencode") / "skills"
STATE_REL = SKILLS_DIR / ".sync" / "estado.json"
BACKUP_REL = SKILLS_DIR / ".sync" / "backups"
SCHEMA = 1

MAIN_SKILL = "utilidades-python"
EXT_SKILL = "utilidades-python-extensiones"
COBERTURA = {
    "utilidades-python-archivos": ["csv_writer", "json_writer", "text_writer"],
    "utilidades-python-errores": ["error_system", "enviar_notificaciones"],
    "utilidades-python-correo": ["enviar_correo"],
    "utilidades-python-fechas": ["time_utils"],
    "utilidades-python-mantenimiento": [
        "check_updates",
        "extensiones/check_updates.py",
        "scripts/validar.sh",
    ],
    EXT_SKILL: [],
}
ALL_SKILLS = [MAIN_SKILL, *COBERTURA.keys()]
EXT_PREFIX = "extensiones/"

VERSION_RE = re.compile(r'__version__\s*=\s*["\']([\d.]+)["\']')
ENV_EXAMPLE_RE = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*=")
COMPOSE_VAR_RE = re.compile(r"\$\{([A-Z][A-Z0-9_]*)")
PY_ENV_RE = re.compile(r"os\.getenv\(\s*[\"']([A-Z][A-Z0-9_]*)[\"']")
FENCE_RE = re.compile(r"```python\n(.*?)```", re.DOTALL)
REF_RE = re.compile(r"references/[A-Za-z0-9_./-]+")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_hash(path: Path) -> str:
    return sha(path.read_text(encoding="utf-8", errors="replace"))


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def git(root: Path, *args: str) -> str | None:
    try:
        out = subprocess.run(
            ["git", *args], cwd=root, capture_output=True, text=True, timeout=5
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return out.stdout.strip()


def git_meta(root: Path) -> tuple[str | None, bool]:
    commit = git(root, "rev-parse", "HEAD")
    status = git(root, "status", "--porcelain")
    return commit, bool(status)


def owner_of(unit: str, snapshot: dict[str, Any]) -> str | None:
    if unit in snapshot.get("unidades", {}):
        for skill, units in COBERTURA.items():
            if unit in units:
                return skill
        return None
    if unit in snapshot.get("herramientas", {}):
        for skill, units in COBERTURA.items():
            if unit in units:
                return skill
        return None
    if unit in snapshot.get("extensiones", {}):
        return EXT_SKILL
    return None


def _arg_text(node: ast.AST | None) -> str | None:
    if node is None:
        return None
    return ast.unparse(node)


def _format_args(args: ast.arguments) -> str:
    parts: list[str] = []
    positional = list(args.posonlyargs) + list(args.args)
    defaults: list[ast.AST | None] = [None] * (len(positional) - len(args.defaults))
    defaults.extend(args.defaults)
    for index, (arg, default) in enumerate(zip(positional, defaults)):
        if index == len(args.posonlyargs) and args.posonlyargs:
            parts.append("/")
        text = arg.arg
        if arg.annotation is not None:
            text += f": {ast.unparse(arg.annotation)}"
        if default is not None:
            text += f" = {ast.unparse(default)}"
        parts.append(text)
    if args.vararg is not None:
        text = f"*{args.vararg.arg}"
        if args.vararg.annotation is not None:
            text += f": {ast.unparse(args.vararg.annotation)}"
        parts.append(text)
    elif args.kwonlyargs:
        parts.append("*")
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        text = arg.arg
        if arg.annotation is not None:
            text += f": {ast.unparse(arg.annotation)}"
        if default is not None:
            text += f" = {ast.unparse(default)}"
        parts.append(text)
    if args.kwarg is not None:
        text = f"**{args.kwarg.arg}"
        if args.kwarg.annotation is not None:
            text += f": {ast.unparse(args.kwarg.annotation)}"
        parts.append(text)
    return ", ".join(parts)


def _signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    result = f"{node.name}({_format_args(node.args)})"
    if node.returns is not None:
        result += f" -> {ast.unparse(node.returns)}"
    return result


def extract_api(tree: ast.Module) -> list[dict[str, Any]]:
    api: list[dict[str, Any]] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not node.name.startswith("_"):
                api.append({"tipo": "funcion", "nombre": node.name, "firma": _signature(node)})
        elif isinstance(node, ast.ClassDef):
            if node.name.startswith("_"):
                continue
            methods = []
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if not item.name.startswith("_"):
                        methods.append({"nombre": item.name, "firma": _signature(item)})
            api.append({"tipo": "clase", "nombre": node.name, "metodos": methods})
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if (
                    isinstance(target, ast.Name)
                    and target.id.isupper()
                    and len(target.id) > 1
                    and not target.id.startswith("_")
                ):
                    try:
                        value = ast.unparse(node.value)
                    except Exception:
                        value = "?"
                    api.append({"tipo": "constante", "nombre": target.id, "valor": value[:200]})
    return api


def extract_env(tree: ast.Module) -> list[dict[str, str | None]]:
    found: dict[str, set[str | None]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            attr = node.func.attr
            base = ast.unparse(node.func.value)
            if attr in ("getenv", "get", "setdefault") and node.args:
                if (attr == "getenv" and base == "os") or (
                    attr in ("get", "setdefault") and base == "os.environ"
                ):
                    first = node.args[0]
                    if isinstance(first, ast.Constant) and isinstance(first.value, str):
                        default = _arg_text(node.args[1]) if len(node.args) > 1 else None
                        found.setdefault(first.value, set()).add(default)
        elif isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute):
            if node.value.attr == "environ":
                sl = node.slice
                if isinstance(sl, ast.Constant) and isinstance(sl.value, str):
                    found.setdefault(sl.value, set()).add(None)
    result = []
    for name in sorted(found):
        defaults = found[name]
        non_none = sorted(value for value in defaults if value is not None)
        result.append({"nombre": name, "default": non_none[0] if non_none else None})
    return result


def extract_imports(tree: ast.Module) -> dict[str, list[str]]:
    internal: set[str] = set()
    external: set[str] = set()
    stdlib = getattr(sys, "stdlib_module_names", set())
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                if node.module:
                    internal.add(node.module.split(".")[0])
                else:
                    internal.update(alias.name for alias in node.names)
            elif node.module:
                top = node.module.split(".")[0]
                if top == "utils":
                    internal.add(node.module.split(".")[1] if "." in node.module else "")
                elif top in stdlib:
                    continue
                else:
                    external.add(top)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top == "utils":
                    internal.add(alias.name.split(".")[1] if "." in alias.name else "")
                elif top not in stdlib:
                    external.add(top)
    return {"internas": sorted(x for x in internal if x), "externas": sorted(external)}


def has_self_check(tree: ast.Module) -> bool:
    for node in tree.body:
        if isinstance(node, ast.If) and isinstance(node.test, ast.Compare):
            left = ast.unparse(node.test.left)
            if left == "__name__":
                return True
    return False


def _description_from_header(text: str) -> str:
    lines = text.splitlines()
    for index, line in enumerate(lines[:20]):
        match = re.match(r"^#\s*Descripción:\s*(.+)$", line)
        if not match:
            continue
        parts = [match.group(1).strip()]
        for extra in lines[index + 1:]:
            if not extra.startswith("#") or extra.startswith("# __version__") or extra.startswith("# utilidades-python:"):
                break
            content = extra.lstrip("#").strip()
            if not content:
                break
            parts.append(content)
        return " ".join(parts)
    return ""


def parse_python_unit(path: Path, root: Path) -> dict[str, Any]:
    text = read(path)
    tree = ast.parse(text, filename=str(path))
    version_match = VERSION_RE.search("\n".join(text.splitlines()[:12]))
    description = _description_from_header(text)
    if not description and ast.get_docstring(tree):
        description = ast.get_docstring(tree).splitlines()[0].strip()
    deps = extract_imports(tree)
    deps["internas"] = [name for name in deps["internas"] if name != path.stem]
    return {
        "tipo": "utilidad" if path.parent.name == "utils" else "herramienta",
        "archivo": path.relative_to(root).as_posix(),
        "version": version_match.group(1) if version_match else None,
        "hash": sha(text),
        "descripcion": description,
        "api": extract_api(tree),
        "env": extract_env(tree),
        "dependencias": deps,
        "self_check": has_self_check(tree),
    }


def parse_tool(path: Path, root: Path) -> dict[str, Any]:
    if path.suffix == ".py":
        data = parse_python_unit(path, root)
        data["tipo"] = "herramienta"
        return data
    text = read(path)
    return {
        "tipo": "validacion",
        "archivo": path.relative_to(root).as_posix(),
        "hash": sha(text),
    }


def _extension_description(path: Path) -> str:
    if not path.is_file():
        return ""
    parts: list[str] = []
    for line in read(path).splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            if parts:
                break
            continue
        parts.append(stripped)
    return " ".join(parts)


def _ignored_dirs(folder: Path) -> set[str]:
    gitignore = folder / ".gitignore"
    if not gitignore.is_file():
        return set()
    ignored = set()
    for line in read(gitignore).splitlines():
        line = line.strip()
        if line and not line.startswith("#") and line.endswith("/"):
            ignored.add(line.rstrip("/"))
    return ignored


def scan_extensions(root: Path) -> dict[str, Any]:
    base = root / "extensiones"
    result: dict[str, Any] = {}
    if not base.is_dir():
        return result
    for folder in sorted(p for p in base.iterdir() if p.is_dir()):
        dockerfile = folder / "Dockerfile"
        if not dockerfile.is_file():
            continue
        ignored_dirs = _ignored_dirs(folder)
        files: dict[str, str] = {}
        env: set[str] = set()
        for path in sorted(folder.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(folder)
            if any(part in {"__pycache__", ".venv", ".git", ".pytest_cache"} for part in rel.parts):
                continue
            if ignored_dirs & set(rel.parts[:-1]):
                continue
            if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
                continue
            if path.suffix == ".pyc":
                continue
            files[rel.as_posix()] = file_hash(path)
            if path.name == ".env.example" or (
                path.name == "README.md" and not (folder / ".env.example").is_file()
            ):
                for line in read(path).splitlines():
                    match = ENV_EXAMPLE_RE.match(line)
                    if match:
                        env.add(match.group(1))
            if path.suffix == ".py":
                env.update(PY_ENV_RE.findall(read(path)))
            if path.name.startswith("compose.y") and path.suffix in {".yml", ".yaml"}:
                env.update(COMPOSE_VAR_RE.findall(read(path)))
        docker_text = read(dockerfile)
        version_match = VERSION_RE.search("\n".join(docker_text.splitlines()[:10]))
        requirements: list[str] = []
        req = folder / "requirements.txt"
        if req.is_file():
            requirements = [
                line.strip()
                for line in read(req).splitlines()
                if line.strip() and not line.strip().startswith("#")
            ]
        copies_utils = "COPY utils/" in docker_text
        result[folder.name] = {
            "version": version_match.group(1) if version_match else None,
            "hash": sha(docker_text),
            "archivos": files,
            "env": sorted(env),
            "requirements": requirements,
            "copia_utils": copies_utils,
            "contexto_build": "raiz_repo" if copies_utils else "extension",
            "descripcion": _extension_description(folder / "README.md"),
        }
    return result


def _markdown_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("## ") or line.startswith("### "):
            current = line.strip()
            sections.setdefault(current, [])
        elif current is not None:
            sections[current].append(line)
    return {name: sha("\n".join(lines).strip()) for name, lines in sections.items()}


def scan_docs(root: Path, extensions: dict[str, Any]) -> dict[str, Any]:
    paths = [
        "README.md",
        "TUTORIAL.md",
        "CHANGELOG.md",
        "utils/GUIA_IA.md",
        "docs/arquitectura.md",
        "docs/operacion.md",
        "extensiones/README.md",
        "extensiones/GUIA_IA.md",
    ]
    paths.extend(f"extensiones/{name}/README.md" for name in extensions)
    docs: dict[str, Any] = {}
    for rel in paths:
        path = root / rel
        if not path.is_file():
            continue
        text = read(path)
        docs[rel] = {"hash": sha(text), "secciones": _markdown_sections(text)}
    return docs


def build_snapshot(root: Path) -> dict[str, Any]:
    units: dict[str, Any] = {}
    for path in sorted((root / "utils").glob("*.py")):
        if path.name == "__init__.py":
            continue
        units[path.stem] = parse_python_unit(path, root)

    tools: dict[str, Any] = {}
    ext_tool = root / "extensiones" / "check_updates.py"
    if ext_tool.is_file():
        tools["extensiones/check_updates.py"] = parse_tool(ext_tool, root)
    validar = root / "scripts" / "validar.sh"
    if validar.is_file():
        tools["scripts/validar.sh"] = parse_tool(validar, root)

    extensions = scan_extensions(root)
    commit, dirty = git_meta(root)
    return {
        "schema": SCHEMA,
        "commit": commit,
        "dirty": dirty,
        "unidades": units,
        "herramientas": tools,
        "extensiones": extensions,
        "documentacion": scan_docs(root, extensions),
    }


def _load_state(root: Path) -> dict[str, Any] | None:
    path = root / STATE_REL
    if not path.is_file():
        return None
    return json.loads(read(path))


def _api_names(api: list[dict[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for item in api:
        if item["tipo"] == "clase":
            result[item["nombre"]] = {m["nombre"]: m["firma"] for m in item.get("metodos", [])}
        elif item["tipo"] == "funcion":
            result[item["nombre"]] = item["firma"]
        else:
            result[item["nombre"]] = item.get("valor")
    return result


def _env_map(env: list[dict[str, Any]]) -> dict[str, set[str | None]]:
    result: dict[str, set[str | None]] = {}
    for item in env:
        result.setdefault(item["nombre"], set()).add(item.get("default"))
    return result


def _doc_affected(path: str, sections: list[str], snapshot: dict[str, Any]) -> list[str]:
    if path == "utils/GUIA_IA.md" or path == "TUTORIAL.md":
        skills: set[str] = set()
        for section in sections:
            for unit in snapshot.get("unidades", {}):
                if re.search(rf"(?<![A-Za-z0-9_]){re.escape(unit)}(?![A-Za-z0-9_])", section):
                    owner = owner_of(unit, snapshot)
                    if owner:
                        skills.add(owner)
        if not skills:
            skills.update({MAIN_SKILL, "utilidades-python-mantenimiento"})
        return sorted(skills)
    if path.startswith("extensiones/"):
        return [EXT_SKILL]
    return [MAIN_SKILL, "utilidades-python-mantenimiento"]


def compare_snapshots(old: dict[str, Any], new: dict[str, Any]) -> list[dict[str, Any]]:
    changes: list[dict[str, Any]] = []

    def add(kind: str, unit: str, detail: str, skills: list[str] | None = None) -> None:
        changes.append(
            {
                "tipo": kind,
                "unidad": unit,
                "detalle": detail,
                "skills": skills if skills is not None else [],
            }
        )

    for group in ("unidades", "herramientas"):
        old_group = old.get(group, {})
        new_group = new.get(group, {})
        for unit in sorted(set(new_group) - set(old_group)):
            owner = owner_of(unit, new)
            add("nueva", unit, "unidad nueva" if group == "unidades" else "herramienta nueva",
                [owner] if owner else [])
            if not owner:
                add("sin_cobertura", unit, "no tiene skill responsable", [])
        for unit in sorted(set(old_group) - set(new_group)):
            owner = owner_of(unit, old)
            add("eliminada", unit, "unidad eliminada", [owner] if owner else [])
        for unit in sorted(set(old_group) & set(new_group)):
            a, b = old_group[unit], new_group[unit]
            owner = owner_of(unit, new) or owner_of(unit, old)
            skills = [owner] if owner else []
            if a.get("version") != b.get("version"):
                add("version", unit, f"{a.get('version')} -> {b.get('version')}", skills)
            if a.get("hash") != b.get("hash"):
                add("codigo", unit, "contenido del archivo cambiado", skills)
            if a.get("api") != b.get("api"):
                old_names, new_names = _api_names(a.get("api", [])), _api_names(b.get("api", []))
                added = sorted(set(new_names) - set(old_names))
                removed = sorted(set(old_names) - set(new_names))
                changed = sorted(
                    name for name in set(old_names) & set(new_names)
                    if old_names[name] != new_names[name]
                )
                detail = []
                if added:
                    detail.append("añadidos=" + ",".join(added))
                if removed:
                    detail.append("eliminados=" + ",".join(removed))
                if changed:
                    detail.append("modificados=" + ",".join(changed))
                add("api", unit, "; ".join(detail) or "API pública cambiada", skills)
            if a.get("env") != b.get("env"):
                old_env, new_env = _env_map(a.get("env", [])), _env_map(b.get("env", []))
                detail = []
                if set(new_env) - set(old_env):
                    detail.append("nuevas=" + ",".join(sorted(set(new_env) - set(old_env))))
                if set(old_env) - set(new_env):
                    detail.append("eliminadas=" + ",".join(sorted(set(old_env) - set(new_env))))
                for name in sorted(set(old_env) & set(new_env)):
                    if old_env[name] != new_env[name]:
                        detail.append(f"default cambiado={name}")
                add("env", unit, "; ".join(detail), skills)
            if a.get("dependencias") != b.get("dependencias"):
                add("dependencias", unit, "imports internos/externos cambiados", skills)
            if a.get("self_check") != b.get("self_check"):
                add("self_check", unit, "presencia de self-check cambiada", skills)

    old_ext, new_ext = old.get("extensiones", {}), new.get("extensiones", {})
    for name in sorted(set(new_ext) - set(old_ext)):
        add("extension_nueva", name, "extensión nueva", [EXT_SKILL])
    for name in sorted(set(old_ext) - set(new_ext)):
        add("extension_eliminada", name, "extensión eliminada", [EXT_SKILL])
    for name in sorted(set(old_ext) & set(new_ext)):
        a, b = old_ext[name], new_ext[name]
        if a.get("version") != b.get("version"):
            add("extension_version", name, f"{a.get('version')} -> {b.get('version')}", [EXT_SKILL])
        if a.get("hash") != b.get("hash"):
            add("extension_dockerfile", name, "Dockerfile cambiado", [EXT_SKILL])
        if a.get("archivos") != b.get("archivos"):
            old_files, new_files = a.get("archivos", {}), b.get("archivos", {})
            diff = sorted(
                set(new_files) - set(old_files)
                | set(old_files) - set(new_files)
                | {f for f in set(old_files) & set(new_files) if old_files[f] != new_files[f]}
            )
            add("extension_archivos", name, "archivos cambiados: " + ", ".join(diff), [EXT_SKILL])
        if a.get("env") != b.get("env"):
            add("extension_env", name, "variables de entorno cambiadas", [EXT_SKILL])
        if a.get("requirements") != b.get("requirements"):
            add("extension_requirements", name, "requirements cambiados", [EXT_SKILL])
        if a.get("copia_utils") != b.get("copia_utils"):
            add("extension_build", name, "relación con utils/ cambiada", [EXT_SKILL])

    old_docs, new_docs = old.get("documentacion", {}), new.get("documentacion", {})
    for path in sorted(set(old_docs) | set(new_docs)):
        a, b = old_docs.get(path), new_docs.get(path)
        if a == b:
            continue
        changed_sections: list[str] = []
        if a and b:
            old_sec, new_sec = a.get("secciones", {}), b.get("secciones", {})
            changed_sections = sorted(
                key for key in set(old_sec) | set(new_sec) if old_sec.get(key) != new_sec.get(key)
            )
        elif b:
            changed_sections = sorted(b.get("secciones", {}))
        elif a:
            changed_sections = sorted(a.get("secciones", {}))
        skills = _doc_affected(path, changed_sections, new)
        detail = path
        if changed_sections:
            detail += " (" + "; ".join(changed_sections[:5]) + ")"
        add("documentacion", path, detail, skills)

    return changes


def _unit_entries(snapshot: dict[str, Any]) -> dict[str, dict[str, Any]]:
    entries: dict[str, dict[str, Any]] = {}
    entries.update(snapshot.get("unidades", {}))
    entries.update(snapshot.get("herramientas", {}))
    return entries


def _owned_units(skill: str, snapshot: dict[str, Any]) -> list[str]:
    if skill == EXT_SKILL:
        return []
    entries = _unit_entries(snapshot)
    return [unit for unit in COBERTURA.get(skill, []) if unit in entries]


def _symbol_lines(item: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    if item["tipo"] == "funcion":
        lines.append(f"- `{item['firma']}`")
    elif item["tipo"] == "clase":
        lines.append(f"- `class {item['nombre']}`")
        for method in item.get("metodos", []):
            lines.append(f"  - `{method['firma']}`")
    else:
        lines.append(f"- `{item['nombre']} = {item.get('valor', '')}`")
    return lines


def render_catalogo(snapshot: dict[str, Any]) -> str:
    lines = [
        "<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->",
        "# Catálogo de utilidades",
        "",
        "| Utilidad | Versión | Skill responsable | Dependencias internas | Para qué sirve |",
        "|---|---|---|---|---|",
    ]
    for unit, data in snapshot.get("unidades", {}).items():
        owner = owner_of(unit, snapshot) or "sin cobertura"
        deps = ", ".join(data.get("dependencias", {}).get("internas", [])) or "—"
        desc = (data.get("descripcion") or "").replace("|", "\\|")
        lines.append(
            f"| `{unit}` | {data.get('version') or '?'} | `{owner}` | {deps} | {desc} |"
        )
    tools = snapshot.get("herramientas", {})
    if tools:
        lines.extend(["", "## Herramientas de mantenimiento", "", "| Herramienta | Skill responsable |", "|---|---|"])
        for unit in tools:
            owner = owner_of(unit, snapshot) or "sin cobertura"
            lines.append(f"| `{unit}` | `{owner}` |")
    extensions = snapshot.get("extensiones", {})
    if extensions:
        lines.extend(["", "## Extensiones Docker", "", "| Extensión | Versión | Skill responsable |", "|---|---|---|"])
        for name, data in extensions.items():
            lines.append(f"| `{name}` | {data.get('version') or '?'} | `{EXT_SKILL}` |")
    return "\n".join(lines) + "\n"


def render_api(skill: str, snapshot: dict[str, Any]) -> str:
    lines = [
        "<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->",
        f"# API generada — `{skill}`",
        "",
        "Contrato extraído del código actual. La semántica, límites y ejemplos viven en `SKILL.md` y las referencias manuales.",
        "",
    ]
    entries = _unit_entries(snapshot)
    for unit in _owned_units(skill, snapshot):
        data = entries[unit]
        lines.extend([
            f"## `{unit}` ({data.get('version') or 'sin versión'})",
            "",
            f"- Archivo: `{data.get('archivo', unit)}`",
            f"- Self-check: `{_self_check_command(unit, data)}`" if data.get("self_check") else "- Self-check: no",
            "",
        ])
        if data.get("api"):
            lines.append("### Símbolos públicos")
            for item in data["api"]:
                lines.extend(_symbol_lines(item))
            lines.append("")
        env = data.get("env", [])
        if env:
            lines.append("### Variables de entorno")
            for item in env:
                default = item.get("default")
                suffix = f" — default `{default}`" if default is not None else ""
                lines.append(f"- `{item['nombre']}`{suffix}")
            lines.append("")
        deps = data.get("dependencias", {})
        lines.append("### Dependencias")
        lines.append("- Internas: " + (", ".join(f"`{x}`" for x in deps.get("internas", [])) or "ninguna"))
        lines.append("- Externas: " + (", ".join(f"`{x}`" for x in deps.get("externas", [])) or "ninguna"))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _self_check_command(unit: str, data: dict[str, Any]) -> str:
    if data.get("archivo", "").startswith("utils/"):
        return f"python -m utils.{unit}"
    if unit == "extensiones/check_updates.py":
        return "python extensiones/check_updates.py"
    if unit == "scripts/validar.sh":
        return "./scripts/validar.sh"
    return "—"


def render_extension_catalog(snapshot: dict[str, Any]) -> str:
    lines = [
        "<!-- GENERADO por scripts/skills_sync.py. No editar a mano. -->",
        "# Catálogo de extensiones",
        "",
        "| Extensión | Versión | Contexto de build | Copia `utils/` | Para qué sirve |",
        "|---|---|---|---|---|",
    ]
    for name, data in snapshot.get("extensiones", {}).items():
        desc = (data.get("descripcion") or "").replace("|", "\\|")
        lines.append(
            f"| `{name}` | {data.get('version') or '?'} | `{data.get('contexto_build')}` | "
            f"{'sí' if data.get('copia_utils') else 'no'} | {desc} |"
        )
    lines.append("")
    for name, data in snapshot.get("extensiones", {}).items():
        lines.extend([
            f"## `{name}`",
            "",
            f"- Dockerfile: `extensiones/{name}/Dockerfile` ({data.get('version') or 'sin versión'})",
            f"- Contexto de build: `{data.get('contexto_build')}`",
            f"- Dependencias Python: {', '.join(f'`{r}`' for r in data.get('requirements', [])) or 'ninguna'}",
            "- Variables de entorno: " + (", ".join(f"`{v}`" for v in data.get("env", [])) or "ninguna"),
            "",
        ])
    return "\n".join(lines).rstrip() + "\n"


def generated_contents(root: Path, snapshot: dict[str, Any]) -> dict[str, str]:
    skills_dir = root / SKILLS_DIR
    result: dict[str, str] = {
        (skills_dir / MAIN_SKILL / "references" / "catalogo.md").relative_to(root).as_posix(): render_catalogo(snapshot)
    }
    for skill in COBERTURA:
        if _owned_units(skill, snapshot):
            result[(skills_dir / skill / "references" / "api-generada.md").relative_to(root).as_posix()] = render_api(skill, snapshot)
    if snapshot.get("extensiones"):
        result[(skills_dir / EXT_SKILL / "references" / "catalogo-extensiones.md").relative_to(root).as_posix()] = render_extension_catalog(snapshot)
    return result


def _estado_skill(skill: str, snapshot: dict[str, Any], stamp: str) -> dict[str, Any]:
    entries = _unit_entries(snapshot)
    covered = _owned_units(skill, snapshot)
    versions = {unit: entries[unit].get("version") for unit in covered}
    ext_versions = {}
    if skill == EXT_SKILL:
        ext_versions = {name: data.get("version") for name, data in snapshot.get("extensiones", {}).items()}
    return {
        "skill": skill,
        "cubre": covered,
        "versiones": versions,
        "extensiones": ext_versions,
        "commit": snapshot.get("commit"),
        "dirty": snapshot.get("dirty"),
        "sincronizado": stamp,
    }


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _backup(root: Path, path: Path) -> None:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    target = root / BACKUP_REL / stamp / path.relative_to(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, target)


def cmd_comprobar(root: Path) -> int:
    old = _load_state(root)
    if old is None:
        print("No hay estado de sincronización. Ejecuta 'registrar' tras revisar las skills.")
        return 1
    new = build_snapshot(root)
    changes = compare_snapshots(old, new)
    if not changes:
        print("Skills al día con el código y la documentación.")
        return 0
    print(f"Se detectaron {len(changes)} cambios:")
    for change in changes:
        skills = ", ".join(change["skills"]) or "sin skill"
        print(f"- [{change['tipo']}] {change['unidad']}: {change['detalle']} -> {skills}")
    print("\nRevisa las skills afectadas, ejecuta 'actualizar', edita lo manual, 'verificar' y 'registrar'.")
    return 1


def cmd_actualizar(root: Path, force: bool) -> int:
    old = _load_state(root)
    snapshot = build_snapshot(root)
    contents = generated_contents(root, snapshot)
    old_generated = old.get("generados", {}) if old else {}
    for rel, content in contents.items():
        path = root / rel
        if path.is_file():
            current = sha(read(path))
            expected_old = old_generated.get(rel)
            if expected_old is not None and current != expected_old and not force:
                print(f"ERROR: {rel} fue modificado manualmente. Usa --forzar para respaldarlo y regenerarlo.")
                return 1
            if current == sha(content):
                continue
            if expected_old is not None and current != expected_old and force:
                _backup(root, path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Actualizado: {rel}")
    print("Referencias generadas actualizadas. No se tocaron archivos manuales.")
    return 0


def _frontmatter(path: Path) -> dict[str, str]:
    lines = read(path).splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    result: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            result[key.strip()] = value.strip().strip("\"'")
    return result


def _public_names(data: dict[str, Any]) -> set[str]:
    return set(_api_names(data.get("api", [])))


def verify_root(root: Path, snapshot: dict[str, Any] | None = None) -> list[str]:
    errors: list[str] = []
    snapshot = snapshot or build_snapshot(root)
    skills_dir = root / SKILLS_DIR
    if not skills_dir.is_dir():
        return [f"No existe {SKILLS_DIR}"]
    for skill in ALL_SKILLS:
        skill_dir = skills_dir / skill
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Falta {skill_md.relative_to(root)}")
            continue
        fm = _frontmatter(skill_md)
        if not fm.get("name"):
            errors.append(f"{skill}: falta frontmatter name")
        if not fm.get("description"):
            errors.append(f"{skill}: falta frontmatter description")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", skill):
            errors.append(f"{skill}: ID no válido")
        body = read(skill_md)
        for ref in sorted(set(REF_RE.findall(body))):
            if not (skill_dir / ref).exists():
                errors.append(f"{skill}: referencia inexistente {ref}")
        for block in FENCE_RE.findall(body):
            try:
                compile(block, f"{skill}/SKILL.md", "exec")
            except SyntaxError as exc:
                errors.append(f"{skill}: ejemplo Python no compila: {exc}")
                continue
            try:
                tree = ast.parse(block)
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("utils."):
                    parts = node.module.split(".")
                    unit = parts[1] if len(parts) > 1 else ""
                    if unit not in snapshot.get("unidades", {}):
                        errors.append(f"{skill}: importa utilidad inexistente utils.{unit}")
                        continue
                    public = _public_names(snapshot["unidades"][unit])
                    for alias in node.names:
                        if alias.name != "*" and alias.name not in public:
                            errors.append(f"{skill}: importa símbolo inexistente utils.{unit}.{alias.name}")
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.startswith("utils."):
                            unit = alias.name.split(".")[1]
                            if unit not in snapshot.get("unidades", {}):
                                errors.append(f"{skill}: importa utilidad inexistente {alias.name}")

    expected = generated_contents(root, snapshot)
    for rel, content in expected.items():
        path = root / rel
        if not path.is_file():
            errors.append(f"Falta archivo generado {rel}")
        elif read(path) != content:
            errors.append(f"Archivo generado desactualizado: {rel} (ejecuta 'actualizar')")

    covered = {unit for units in COBERTURA.values() for unit in units}
    for unit in snapshot.get("unidades", {}):
        if unit not in covered:
            errors.append(f"Utilidad sin skill responsable: {unit}")
    for unit in snapshot.get("herramientas", {}):
        if unit not in covered:
            errors.append(f"Herramienta sin skill responsable: {unit}")
    if snapshot.get("extensiones") and EXT_SKILL not in ALL_SKILLS:
        errors.append("Extensiones sin skill responsable")

    state = _load_state(root)
    if state is not None:
        for skill in ALL_SKILLS:
            rel = (SKILLS_DIR / skill / "references" / "estado.json").as_posix()
            path = root / rel
            if not path.is_file():
                errors.append(f"Falta {rel}")
                continue
            data = json.loads(read(path))
            expected_data = _estado_skill(skill, state, data.get("sincronizado", ""))
            expected_data["sincronizado"] = data.get("sincronizado")
            if data != expected_data:
                errors.append(f"{rel} no coincide con el estado registrado")
    if not (root / "docs" / "skills.md").is_file():
        errors.append("Falta docs/skills.md")
    return errors


def cmd_verificar(root: Path) -> int:
    errors = verify_root(root)
    if errors:
        print("Verificación fallida:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Skills verificadas correctamente.")
    return 0


def cmd_registrar(root: Path, force: bool) -> int:
    snapshot = build_snapshot(root)
    errors = verify_root(root, snapshot)
    if errors:
        print("No se registra: la verificación falló.")
        for error in errors:
            print(f"- {error}")
        return 1
    old = _load_state(root)
    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    contents = generated_contents(root, snapshot)
    state_files: dict[str, str] = {}
    for skill in ALL_SKILLS:
        rel = (SKILLS_DIR / skill / "references" / "estado.json").as_posix()
        data = _estado_skill(skill, snapshot, stamp)
        state_files[rel] = json.dumps(data, ensure_ascii=False, indent=2) + "\n"

    old_generated = old.get("generados", {}) if old else {}
    for rel, content in state_files.items():
        path = root / rel
        if path.is_file() and rel in old_generated:
            current = sha(read(path))
            if current != old_generated[rel] and not force:
                print(f"ERROR: {rel} fue modificado manualmente. Usa --forzar para respaldarlo.")
                return 1
            if current != old_generated[rel] and force:
                _backup(root, path)
    for rel, content in contents.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    for rel, content in state_files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    generados = {rel: sha(content) for rel, content in {**contents, **state_files}.items()}
    new_state = dict(snapshot)
    new_state["generado"] = stamp
    new_state["generados"] = generados
    _write_json(root / STATE_REL, new_state)
    print(f"Estado registrado: {len(snapshot['unidades'])} utilidades, "
          f"{len(snapshot['extensiones'])} extensiones, commit={snapshot['commit']}, dirty={snapshot['dirty']}")
    return 0


def cmd_instalar(root: Path, target: str, aplicar: bool, config: str | None) -> int:
    project = Path(target).expanduser().resolve()
    if not project.is_dir():
        print(f"ERROR: el proyecto no existe: {project}")
        return 2
    source = (root / SKILLS_DIR).resolve()
    config_path = Path(config).expanduser() if config else project / "opencode.json"
    if not config_path.is_absolute():
        config_path = project / config_path
    entry = str(source)
    print(f"Skill source: {entry}")
    print(f"Config destino: {config_path}")
    print(json.dumps({"$schema": "https://opencode.ai/config.json", "skills": [entry]}, indent=2))
    if not aplicar:
        print("\nDry-run: usa --aplicar para modificar la configuración del proyecto.")
        return 0

    if config_path.exists():
        try:
            data = json.loads(read(config_path))
        except json.JSONDecodeError as exc:
            print(f"ERROR: {config_path} no es JSON estricto ({exc}). No se modifica; añade la entrada a mano.")
            return 2
        if not isinstance(data, dict):
            print(f"ERROR: {config_path} no contiene un objeto JSON.")
            return 2
        skills = data.get("skills")
        if skills is None:
            data["skills"] = [entry]
        elif isinstance(skills, list):
            if entry in skills:
                print("La entrada ya existe; no se modifica nada.")
                return 0
            skills.append(entry)
        else:
            print("ERROR: 'skills' no es una lista; no se modifica.")
            return 2
        backup = config_path.with_name(config_path.name + ".bak")
        shutil.copy2(config_path, backup)
    else:
        data = {"$schema": "https://opencode.ai/config.json", "skills": [entry]}
        config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Configuración actualizada: {config_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(ROOT), help="raíz del repositorio (por defecto, la del script)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("comprobar", help="detecta cambios respecto al estado registrado")
    p_act = sub.add_parser("actualizar", help="regenera catálogos y referencias de API")
    p_act.add_argument("--forzar", action="store_true")
    sub.add_parser("verificar", help="valida skills, ejemplos y referencias")
    p_reg = sub.add_parser("registrar", help="guarda el estado de sincronización")
    p_reg.add_argument("--forzar", action="store_true")
    p_inst = sub.add_parser("instalar", help="añade la ruta de skills a un proyecto OpenCode")
    p_inst.add_argument("proyecto")
    p_inst.add_argument("--aplicar", action="store_true")
    p_inst.add_argument("--config")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    if args.command == "comprobar":
        return cmd_comprobar(root)
    if args.command == "actualizar":
        return cmd_actualizar(root, args.forzar)
    if args.command == "verificar":
        return cmd_verificar(root)
    if args.command == "registrar":
        return cmd_registrar(root, args.forzar)
    if args.command == "instalar":
        return cmd_instalar(root, args.proyecto, args.aplicar, args.config)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
