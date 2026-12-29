# 犬の一生のルール(画面には関係しない、数字だけの部分)
import json
import os
import settings as S

FILE = "dog.json"
YEAR = S.HOURS_PER_YEAR * 60      # 1歳 = 何分か
LOW = 30                          # これより下がると「足りない」
FULL = 85                         # これより多いときのごはんは食べすぎ


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


class Dog:
    def __init__(self, name, gen=1, album=None):
        self.name = name
        self.gen = gen                  # 何代目か
        self.album = album or []        # お別れした犬 [名前, 歳]
        self.minutes = 0.0              # 一緒に過ごした時間(分)
        self.life = float(S.LIFE_BASE)  # いまの寿命(歳)。育て方で変わる
        self.eat = self.walk = self.pet = 80.0
        self.fat = 0                    # 食べすぎ。散歩で減る

    # ---- 状態 ----
    @property
    def age(self):
        return int(self.minutes / YEAR)

    @property
    def stage(self):
        if self.age < S.PUPPY_UNTIL:
            return "PUP"
        return "OLD" if self.age >= S.OLD_FROM else "DOG"

    @property
    def gone(self):
        return self.minutes >= self.life * YEAR

    def troubles(self):
        t = []
        if self.eat < LOW:
            t.append("HUNGRY")
        if self.walk < LOW:
            t.append("BORED")
        if self.pet < LOW:
            t.append("LONELY")
        if self.fat >= 2:
            t.append("TOO FAT")
        return t

    # ---- 時間がたつ ----
    def tick(self, m):
        self.minutes += m
        self.eat = clamp(self.eat - 100 * m / S.EAT_MINUTES, 0, 100)
        self.walk = clamp(self.walk - 100 * m / S.WALK_MINUTES, 0, 100)
        self.pet = clamp(self.pet - 100 * m / S.PET_MINUTES, 0, 100)
        # 3つのゲージの平均が50より上なら寿命がのび、下なら縮む。食べすぎも縮む
        q = ((self.eat + self.walk + self.pet) / 3 - 50) / 50      # -1 〜 +1
        if self.fat >= 2:
            q = min(q, 0) - 0.5
        self.life += q * (0.35 if q > 0 else 0.5) * m / YEAR
        self.life = clamp(self.life, S.LIFE_MIN, S.LIFE_MAX)

    # ---- お世話 ----
    def do_eat(self):
        if self.eat > FULL:
            self.fat = min(self.fat + 1, 5)     # 食べすぎ
            self.eat = 100.0
            return "FULL!"
        self.eat = min(self.eat + 40, 100.0)
        return "YUM!"

    def do_walk(self):
        self.walk = min(self.walk + 50, 100.0)
        self.fat = max(self.fat - 1, 0)
        return "FUN!"

    def do_pet(self):
        self.pet = min(self.pet + 35, 100.0)
        return "LOVE!"

    # ---- お別れと、次の子 ----
    def farewell(self):
        self.album.append([self.name, self.age])

    def next_dog(self, name):
        return Dog(name, self.gen + 1, self.album[-20:])

    # ---- 保存 ----
    def save(self):
        try:
            with open(FILE + ".tmp", "w") as f:
                json.dump(self.__dict__, f)
            os.rename(FILE + ".tmp", FILE)      # 途中で電源が切れても壊れない
        except OSError:
            pass


def load():
    try:
        with open(FILE) as f:
            data = json.load(f)
        d = Dog(data["name"])
        for k in data:
            setattr(d, k, data[k])
        return d
    except (OSError, ValueError, KeyError):
        return None
