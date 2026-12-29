# DogLifeKit(電子工作キット No.004)

USBを挿すと起きてくる、机の上の小さな犬を育てるキットです。

![DogLifeKit](hero.jpg)

- 商品ページ:https://electricwork.github.io/doglife-kit/
- 説明書(Web版):https://electricwork.github.io/doglife-kit/manual/

## 中身

| フォルダ | 内容 |
|---|---|
| `manual/` | Web説明書(GitHub Pagesで公開) |
| `firmware/` | 本体に入っているMicroPythonのプログラム |

## 配線

| 部品 | ピン | RP2040-Zero |
|---|---|---|
| OLED | GND | GND |
| OLED | VDD | 3V3 |
| OLED | SCK | GP27 |
| OLED | SDA | GP26 |
| ボタンA(左) | - | GP14 |
| ボタンB(右) | - | GP15 |
| ボタン共通 | - | GND |

## 書き込み方

1. [MicroPython(RPI_PICO)](https://micropython.org/download/RPI_PICO/) の `.uf2` を、BOOTボタンを押しながらUSBを挿して出てくる `RPI-RP2` ドライブにコピー
2. `pip install mpremote`
3. `firmware` フォルダで以下を実行

```
mpremote cp ssd1306.py hw.py settings.py art.py kana.py dog.py main.py : + reset
```

## 改造

[Thonny](https://thonny.org/) で本体を開くと、ファイルを直接編集できます。

- 年を取る速さ、寿命、ゲージの減り方:`settings.py`
- 犬の絵:`art.py`

## 使っている文字

かなの表示には、Little Limitの「[美咲フォント](https://littlelimit.net/misaki.htm)」を使っています。
