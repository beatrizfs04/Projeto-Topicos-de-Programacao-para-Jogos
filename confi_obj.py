import json
import os

class ConfObj:
    def __init__(self, filepath="cfg.json"):
        self.filepath = filepath
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w") as f:
                json.dump({}, f, indent=4)

    def read(self):
        with open(self.filepath, "r") as f:
            return json.load(f)

    def write(self, data):
        with open(self.filepath, "w") as f:
            json.dump(data, f, indent=4)

    def _navigate(self, data, key_path, create_missing=False):
        keys = key_path.split(".")
        for key in keys[:-1]:
            if key not in data:
                if create_missing:
                    data[key] = {}
                else:
                    return None, None
            data = data[key]
        return data, keys[-1]

    def get(self, key_path):
        data = self.read()
        parent, key = self._navigate(data, key_path)
        if parent and key in parent:
            return parent[key]
        return None

    def add(self, key_path, value):
        data = self.read()
        parent, key = self._navigate(data, key_path, create_missing=True)
        if key in parent:
            return False
        parent[key] = value
        self.write(data)
        return True

    def update(self, key_path, value):
        data = self.read()
        parent, key = self._navigate(data, key_path)
        if not parent or key not in parent:
            return False
        parent[key] = value
        self.write(data)
        return True

    def delete(self, key_path):
        data = self.read()
        parent, key = self._navigate(data, key_path)
        if not parent or key not in parent:
            return False
        del parent[key]
        self.write(data)
        return True


'''
-------------------------------------------
Exemplo de Utilização da Class
-------------------------------------------
cfg = ConfObj("game_config.json")

------- Adicionar seções e valores 
cfg.add("Player.name", "Alice")
cfg.add("Player.position", [5, 10])
cfg.add("Pickups.number", 3)
cfg.add("Pickups.type", "Ammo")

-------- Ler valores específicos 
print(cfg.get("Player.name"))     # "Alice"
print(cfg.get("Pickups.type"))    # "Ammo"

-------- Atualizar valor existente 
cfg.update("Player.position", [8, 15])

--------- Eliminar um campo 
cfg.delete("Pickups.type")
-------------------------------------------
'''
