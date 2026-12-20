"""Reader for TileZed's SimpleFile text format (BuildingTiles.txt, BuildingFurniture.txt, ...)."""


class Block:
    def __init__(self, name):
        self.name = name
        self.values = []   # list of (key, value)
        self.blocks = []

    def value(self, key, default=None):
        for k, v in self.values:
            if k == key:
                return v
        return default

    def __repr__(self):
        return f"Block({self.name!r}, {len(self.values)} values, {len(self.blocks)} blocks)"


def parse(path):
    root = Block("")
    stack = [root]
    pending = None
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line == "{":
                blk = Block(pending)
                stack[-1].blocks.append(blk)
                stack.append(blk)
                pending = None
            elif line == "}":
                stack.pop()
            elif "=" in line:
                k, v = line.split("=", 1)
                stack[-1].values.append((k.strip(), v.strip()))
            else:
                pending = line
    return root
