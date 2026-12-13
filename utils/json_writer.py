# utilidades-python:json_writer
# Descripción: Escritura/lectura simple de JSON con creación automática de carpetas
# __version__ = "1.0.1"
#
# Clase principal: JsonFileWriter (estado: guarda filepath)
#
# API:
#   w = JsonFileWriter("ruta/data.json")
#   w.write({"a": 1})              # sobrescribe (crea carpetas padre)
#   w.append({"b": 2})             # carga, hace update si dict / extend si list, reescribe
#   w.read()                       # devuelve el JSON o None si no existe / vacío

import json
import os
import tempfile
from typing import Any, Union


class JsonFileWriter:
    def __init__(self, filepath: str):
        self.filepath = filepath

    def write(self, data: Any) -> None:
        parent = os.path.dirname(self.filepath) or "."
        os.makedirs(parent, exist_ok=True)
        # Escritura atómica: serializar en un temporal de la misma carpeta y
        # renombrar sobre el destino. Si la serialización falla o el proceso
        # muere a mitad, el JSON anterior queda intacto en vez de truncado.
        fd, tmp_path = tempfile.mkstemp(dir=parent, prefix=".json_writer-", suffix=".tmp")
        try:
            with os.fdopen(fd, mode='w') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                f.write('\n')
                f.flush()
                os.fsync(f.fileno())
            # mkstemp crea el temporal con 0600; conservar los permisos del
            # fichero anterior si existía para no cambiar quién puede leerlo.
            try:
                os.chmod(tmp_path, os.stat(self.filepath).st_mode)
            except FileNotFoundError:
                pass
            os.replace(tmp_path, self.filepath)
        except BaseException:
            try:
                os.unlink(tmp_path)
            except FileNotFoundError:
                pass
            raise

    def read(self) -> Any:
        if not os.path.isfile(self.filepath):
            return None
        with open(self.filepath, 'r') as f:
            content = f.read().strip()
        if not content:
            return None
        return json.loads(content)

    def append(self, data: Union[list, dict]) -> None:
        existing = self.read()
        if existing is None:
            self.write(data)
            return
        if isinstance(existing, list) and isinstance(data, list):
            existing.extend(data)
        elif isinstance(existing, dict) and isinstance(data, dict):
            existing.update(data)
        else:
            raise TypeError(
                f"append: tipos incompatibles. existente={type(existing).__name__} "
                f"nuevo={type(data).__name__}. Deben coincidir."
            )
        self.write(existing)


if __name__ == "__main__":
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "nested", "subdir", "data.json")
        w = JsonFileWriter(path)

        w.write({"a": 1, "b": [1, 2, 3]})
        assert w.read() == {"a": 1, "b": [1, 2, 3]}

        w.append({"c": "nuevo"})
        assert w.read() == {"a": 1, "b": [1, 2, 3], "c": "nuevo"}

        list_path = os.path.join(tmp, "list.json")
        wl = JsonFileWriter(list_path)
        wl.write([1, 2, 3])
        wl.append([4, 5])
        assert wl.read() == [1, 2, 3, 4, 5]

        empty_path = os.path.join(tmp, "empty.json")
        we = JsonFileWriter(empty_path)
        we.append({"x": 1})
        assert we.read() == {"x": 1}

        inexistente = JsonFileWriter(os.path.join(tmp, "no", "existe.json"))
        assert inexistente.read() is None

        # Escritura atómica: un dato no serializable no destruye el JSON previo
        w.write({"bueno": True})
        try:
            w.write({"malo": object()})
        except TypeError:
            pass
        else:
            raise AssertionError("write con objeto no serializable debe fallar")
        assert w.read() == {"bueno": True}
        assert not [n for n in os.listdir(os.path.dirname(path))
                    if n.startswith(".json_writer-")]

    print("json_writer v1.0.1 OK")
