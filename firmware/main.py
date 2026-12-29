# DogLifeKit  机の上の犬の一生
#   A = えらぶ   B = きめる
#   INFO画面で A+B 長押し = 最初からやり直す
# お試しモード(20秒で1歳。保存しない)
#   A を押しながら電源を入れる = よくお世話した場合
#   B を押しながら電源を入れる = あまりお世話しない場合
import gc
import time
import framebuf
from hw import oled, inp, led, Frame, W, BLUE, YELLOW, WHITE, OFF
import settings as S
import dog as D
import kana

GROUND = 53
MENU = ("EAT", "WALK", "PET", "INFO")
# 名付けの文字。(えらぶ行の見出し, 中の文字)
HIRA = "あいうえおぁぃぅぇぉ かきくけこがぎぐげご さしすせそざじずぜぞ たちつてとだぢづでどっ " \
       "なにぬねの はひふへほばびぶべぼぱぴぷぺぽ まみむめも やゆよゃゅょ らりるれろ わをんー"
KATA = "".join(chr(ord(c) + 0x60) if "ぁ" <= c <= "ん" else c for c in HIRA)
MODES = (HIRA.split(" "), KATA.split(" "),
         ["ABCDEFG", "HIJKLMN", "OPQRSTU", "VWXYZ", "0123456789"],
         ["abcdefg", "hijklmn", "opqrstu", "vwxyz", "0123456789"])
MODE_KEY = ("カナ", "ABC", "abc", "かな")      # 次の文字の種類に切りかえる項目
MAX_NAME = 6
sprites = {}
stage_now = None


def text(s, x, y, c=1):
    kana.text(oled, s, x, y, c)


def center_text(s, y):
    text(s, (W - len(s) * 8) // 2, y)


# ---- 絵の準備 ----
def load_art(stage):
    # 文字の絵を、画面に出せる形に変える
    global stage_now
    if stage == stage_now:
        return
    import sys
    import art
    sprites.clear()
    head = "PUP_" if stage == "PUP" else "DOG_"
    for k in ("SIT1", "SIT2", "WALK1", "WALK2", "EAT1", "EAT2", "SLEEP1", "SLEEP2"):
        rows = getattr(art, head + k)
        w, h = len(rows[0]), len(rows)
        fb = framebuf.FrameBuffer(bytearray((w + 7) // 8 * h), w, h, framebuf.MONO_HLSB)
        for y in range(h):
            for x, c in enumerate(rows[y]):
                if c == "#" or (c == "+" and (x + y) % 2 == 0) or \
                   (c == "f" and (stage == "OLD" or x % 2 or y % 2)):
                    fb.pixel(x, y, 1)
        sprites[k] = (fb, w, h)
    del art
    sys.modules.pop("art", None)
    gc.collect()
    stage_now = stage


def draw(key, cx, base=GROUND):
    fb, w, h = sprites[key]
    oled.blit(fb, int(cx) - w // 2, base - h, 0)


HEART = ("01010", "11111", "11111", "01110", "00100")


def heart(x, y):
    for j, r in enumerate(HEART):
        for i, c in enumerate(r):
            if c == "1":
                oled.pixel(x + i, y + j, 1)


def bubble(s):
    w = len(s) * 8 + 4
    oled.fill_rect(0, 9, w, 11, 0)
    oled.rect(0, 9, w, 11, 1)
    oled.text(s, 2, 11, 1)


def top(d, test):
    text(d.name, 0, 0)
    s = ("TEST " if test else "") + str(d.age) + "Y"
    oled.text(s, W - len(s) * 8, 0, 1)


def meters(d):
    for i, (c, v) in enumerate((("E", d.eat), ("W", d.walk), ("P", d.pet))):
        y = 14 + i * 12
        oled.text(c, 96, y, 1)
        oled.rect(106, y, 22, 7, 1)
        oled.fill_rect(108, y + 2, int(18 * v / 100), 3, 1)


# ---- お世話の動き ----
def act(d, which, test):
    msg = (d.do_eat, d.do_walk, d.do_pet)[which]()
    led(*BLUE)
    fr = Frame(100)
    n = 40 if which == 1 else 24
    for t in range(n):
        inp.update()
        oled.fill(0)
        top(d, test)
        oled.hline(0, GROUND, W, 1)
        k = (t // 2) % 2
        if which == 0:                              # ごはん
            draw("EAT2" if k else "EAT1", 42)
            oled.fill_rect(68, GROUND - 4, 16, 4, 1)
            oled.fill_rect(70, GROUND - 6, max(0, 12 - t // 2), 2, 1)
        elif which == 1:                            # 散歩(けしきが流れる)
            for i in range(3):
                x = (i * 60 - t * 4) % 180 - 26
                oled.vline(x + 6, GROUND - 14, 14, 1)
                oled.fill_rect(x, GROUND - 30, 13, 16, 0)
                oled.ellipse(x + 6, GROUND - 22, 6, 8, 1)
            for i in range((-t * 4) % 16, W, 16):
                oled.pixel(i, GROUND + 4, 1)
            draw("WALK2" if k else "WALK1", 56)
        else:                                       # なでる
            draw("SIT2" if k else "SIT1", 46)
            for i in range(3):
                y = 44 - (t * 2 + i * 12) % 36
                heart(72 + i * 14, y)
        if t > n - 12:
            oled.fill_rect(W - len(msg) * 8 - 2, 11, len(msg) * 8 + 2, 10, 0)
            oled.text(msg, W - len(msg) * 8, 12, 1)
        oled.show()
        fr.wait()
    led(*OFF)


def birthday(d):
    load_art(d.stage)
    led(*YELLOW)
    fr = Frame(150)
    for t in range(24):
        oled.fill(0)
        center_text("HAPPY BIRTHDAY", 0)
        s = str(d.age)
        oled.text(s, 100 - len(s) * 4, 26, 1)
        oled.ellipse(99, 29, 13, 13, 1)
        draw("SIT2" if t % 2 else "SIT1", 46, 62)
        oled.show()
        fr.wait()
    led(*OFF)


# ---- 画面 ----
def wait_button():
    # 離したときに決まる(A+B長押しと区別するため)
    inp.wait_release()
    fr = Frame(30)
    a = b = False
    while True:
        inp.update()
        if inp.exit:
            return "AB"
        a = a or inp.a
        b = b or inp.b
        if (a or b) and not inp.a and not inp.b:
            if a != b:
                return "A" if a else "B"
            a = b = False
        fr.wait()


def pick(title, name, items, i, big):
    # 横にならんだ項目から1つえらぶ。A=つぎ(長押しで早送り) B=きめる
    fr = Frame(30)
    hold = 0
    n = len(items)
    inp.wait_release()
    while True:
        inp.update()
        hold = hold + 1 if inp.a else 0
        if inp.a_just or (hold > 15 and hold % 4 == 0):
            i = (i + 1) % n
        elif inp.b_just:
            return i
        oled.fill(0)
        center_text(title, 0)
        center_text(name + ("_" if len(name) < MAX_NAME else ""), 16)
        for k in range(-2, 3):
            if n < 5 and not 0 <= i + k < n:
                continue
            s = items[(i + k) % n]
            x = 64 + k * big - len(s) * 4
            if k == 0:
                oled.fill_rect(x - 3, 32, len(s) * 8 + 6, 14, 1)
            text(s, x, 35, 0 if k == 0 else 1)
        center_text("A:つぎ B:きめる", 55)
        oled.show()
        fr.wait()


def name_entry(title):
    # 行をえらぶ(あ か さ…) → 文字をえらぶ、の2段階
    name = ""
    mode = 0
    while True:
        rows = MODES[mode]
        items = ["OK"] if name else []
        first = len(items)
        if len(name) < MAX_NAME:
            items += [r[0] for r in rows] if mode < 2 else [r[0] + "-" + r[-1] for r in rows]
            items.append(MODE_KEY[mode])
        if name:
            items.append("けす")
        s = items[pick(title, name, items, 0, 32)]
        if s == "OK":
            return name
        if s == "けす":
            name = name[:-1]
        elif s == MODE_KEY[mode]:
            mode = (mode + 1) % 4
        else:
            row = rows[items.index(s) - first]
            name += row[pick(title, name, list(row), 0, 24)]
            if mode == 2:
                mode = 3                # 大文字のあとは小文字にする(Bell のように)


def info(d):
    # 1枚目: いまの犬   2枚目から: アルバム   戻り値 True = やり直し
    pages = 1 + (len(d.album) + 3) // 4
    p = 0
    while True:
        oled.fill(0)
        if p == 0:
            center_text(d.name + " " + str(d.age) + "Y", 0)
            oled.hline(0, 10, W, 1)
            oled.text("DOG No." + str(d.gen), 0, 15, 1)
            oled.text(str(int(d.minutes // 60)) + "H TOGETHER", 0, 27, 1)
            t = d.troubles()
            oled.text(t[0] if t else "VERY HAPPY", 0, 39, 1)
        else:
            center_text("ALBUM", 0)
            oled.hline(0, 10, W, 1)
            for i, (n, a) in enumerate(d.album[::-1][p * 4 - 4:p * 4]):
                text(n, 0, 14 + i * 10)
                s = str(a) + "Y"
                oled.text(s, W - len(s) * 8, 14 + i * 10, 1)
        center_text("A:NEXT B:BACK", 56)
        oled.show()
        k = wait_button()
        if k == "B":
            return False
        if k == "A":
            p = (p + 1) % pages
        if k == "AB":
            oled.fill(0)
            center_text("RESTART?", 12)
            center_text("ALBUM TOO", 28)
            center_text("A:NO  B:YES", 52)
            oled.show()
            if wait_button() == "B":
                return True


def goodbye(d):
    # しずかなお別れ
    led(*OFF)
    load_art("OLD")
    fr = Frame(120)
    stars = ((12, 8), (30, 18), (52, 6), (76, 14), (98, 5), (116, 17), (88, 26), (18, 30))
    for t in range(60):
        oled.fill(0)
        for i, (x, y) in enumerate(stars):
            if t > 14 + i * 4:
                oled.pixel(x, y, 1)
                if (t + i * 3) % 12 < 6:
                    oled.hline(x - 1, y, 3, 1)
                    oled.vline(x, y - 1, 3, 1)
        draw("SLEEP2" if t < 30 and (t // 8) % 2 else "SLEEP1", 64, 58)
        oled.hline(0, 58, W, 1)
        oled.show()
        fr.wait()
    oled.fill(0)
    center_text(d.name, 4)
    center_text(str(d.age) + " YEARS", 20)
    center_text("THANK YOU", 34)
    center_text("B:NEW DOG", 54)
    oled.show()


def welcome(d):
    load_art(d.stage)
    led(*YELLOW)
    fr = Frame(130)
    for t in range(20):
        oled.fill(0)
        center_text("HELLO " + d.name, 2)
        draw("SIT2" if t % 2 else "SIT1", 64, 60)
        oled.show()
        fr.wait()
    led(*OFF)


# ---- メイン ----
def care_for(d):        # お試しモードで、自動でお世話する
    if d.eat < 50:
        d.do_eat()
    if d.walk < 50:
        d.do_walk()
    if d.pet < 50:
        d.do_pet()


def live(d, test):
    # 1匹の一生。戻り値 "GONE" = お別れ, "RESET" = やり直し
    sel = 0
    fr = Frame(50)
    speed = D.YEAR / 20 if test else 1 / 60     # 1秒で何分すすむか
    last = time.ticks_ms()
    idle = 0.0                                  # さわっていない時間(分)
    unsaved = 0.0
    age = d.age
    t = 0
    dim = False
    load_art(d.stage)
    inp.wait_release()
    while True:
        now = time.ticks_ms()
        sec = time.ticks_diff(now, last) / 1000
        last = now
        paused = not test and idle >= S.PAUSE_MINUTES
        if not paused:
            left = sec * speed
            while left > 0:                     # お試しモードでも正しく進むよう小分けに
                m = min(left, 1.0)
                d.tick(m)
                if test == "GOOD":
                    care_for(d)
                left -= m
        idle += sec / 60
        unsaved += sec / 60

        if d.gone:
            return "GONE"
        if d.age != age:
            age = d.age
            birthday(d)
            if not test:
                d.save()
                unsaved = 0.0
        load_art(d.stage)
        if not test and not paused and unsaved >= S.SAVE_MINUTES:
            d.save()
            unsaved = 0.0

        inp.update()
        if inp.a_just or inp.b_just:
            woke = paused or dim
            if paused and not test:
                d.save()
            idle = 0.0
            if dim:
                dim = False
                oled.contrast(0xCF)
            if not woke:                        # 暗いときの1回目は起こすだけ
                if inp.a_just:
                    sel = (sel + 1) % 4
                elif sel == 3:
                    if info(d):
                        return "RESET"
                    last = time.ticks_ms()
                else:
                    act(d, sel, test)
                    if not test:
                        d.save()
                        unsaved = 0.0
                inp.update()
            continue
        if not dim and not test and idle >= S.DIM_MINUTES:
            dim = True
            oled.contrast(0x08)

        # 画面を描く
        oled.fill(0)
        if paused:                              # お留守番(焼き付き防止に動かす)
            x = 30 + abs((t // 40) % 80 - 40)
            draw("SLEEP1", x, 40 + (t // 400) % 20)
            oled.text("PAUSE", x - 20, 2 + (t // 400) % 10, 1)
        else:
            top(d, test)
            meters(d)
            oled.hline(0, GROUND, W, 1)
            tr = d.troubles()
            old = d.stage == "OLD"
            # ときどき眠る。年を取るほど長く眠る
            nap = (t // 20) % 60 >= (60 - min(45, 8 + max(0, d.age - S.OLD_FROM + 1) * 5
                                              if old else 8))
            if nap and not tr:
                k = (t // 16) % 2
                draw("SLEEP2" if k else "SLEEP1", 42)
                oled.text("z" if k else "Z", 70, 20 - k * 3, 1)
            else:
                wag = 4 if not tr and not old else 12
                draw("SIT2" if (t // wag) % 2 and not tr else "SIT1", 40)
                if tr:
                    bubble(tr[(t // 40) % len(tr)])
            for i, s in enumerate(MENU):
                x = i * 32
                if i == sel:
                    oled.fill_rect(x, 55, 32, 9, 1)
                oled.text(s, x + (32 - len(s) * 8) // 2, 56, 0 if i == sel else 1)
        oled.show()
        t += 1
        fr.wait()


def main():
    inp.update()
    test = "GOOD" if inp.a else "BAD" if inp.b else None
    if test:
        d = D.Dog("TEST")
        while True:
            if live(d, test) == "GONE":
                d.farewell()
                goodbye(d)
                wait_button()
            d = d.next_dog("TEST")
    d = D.load()
    if d is None:
        d = D.Dog(name_entry("なまえをつけてね"))
        d.save()
        welcome(d)
    while True:
        if live(d, None) == "GONE":
            d.farewell()
            goodbye(d)
            while wait_button() != "B":
                pass
            d = d.next_dog(name_entry("つぎのこのなまえ"))
        else:
            d = D.Dog(name_entry("なまえをつけてね"))
        d.save()
        welcome(d)


main()
