# $\color{#00c853}{\text{Setup လုပ်နည်း}}$

ဒီစာတမ်းက `scripts/01_bw_frequency_to_sampling_frequency.py` နဲ့ `scripts/bw_frequency_app/` package ကို run ဖို့ လိုအပ်တဲ့ environment ကို တည်ဆောက်ခြင်းနဲ့ စစ်ဆေးခြင်းကို ရှင်းပြထားပါတယ်။

## $\color{red}{\text{လိုအပ်သော System Packages}}$

Ubuntu ပေါ်မှာ အောက်ပါ packages တွေကို သုံးပါတယ်။

- `python3` — Python 3.14.4
- `python3-venv` — `scripts/.venv` ဖန်တီးရန်
- `python3-tk` — tkinter နဲ့ Tk 8.6 အတွက်
- `fonts-dejavu-core` — Myanmar font မရှိချိန် fallback symbol font အတွက်

```bash
cd /home/mr_robot/Desktop/control_designs
sudo apt update
sudo apt install -y python3 python3-venv python3-tk fonts-dejavu-core
```

Myanmar စာသားအတွက် `scripts/assets/fonts/NotoSansMyanmar-Variable.ttf` ကို script ထဲမှာ ပါထားပြီး Pillow ရဲ့ RAQM text shaping ကို သုံးပါတယ်။

## $\color{red}{\text{Virtual Environment ဖန်တီးခြင်း}}$

`scripts/.venv` ကို ဖန်တီးပြီး `scripts/requirements.txt` ထဲက version အတိအကျတွေကို install လုပ်ပါ။

```bash
cd /home/mr_robot/Desktop/control_designs
python3 -m venv scripts/.venv
source scripts/.venv/bin/activate
export PYTHONPATH=""
python3 -m pip install -r scripts/requirements.txt
deactivate
```

လက်ရှိ repo မှာ `scripts/.venv` ကို ဖန်တီးပြီး requirements အားလုံး install လုပ်ထားပြီးဖြစ်ပါတယ်။

## $\color{red}{\text{Version အတိအကျတွေ}}$

- Python — 3.14.4
- Tk — 8.6
- pillow — 12.1.1
- matplotlib — 3.10.7
- numpy — 2.6.0
- အခြား transitive dependencies အားလုံး — `scripts/requirements.txt` တွင် ဖော်ပြထားပါတယ်။

## $\color{red}{\text{Install ဖြစ်မဖြစ် စစ်ဆေးခြင်း}}$

```bash
cd /home/mr_robot/Desktop/control_designs
source scripts/.venv/bin/activate
export PYTHONPATH=""
python3 - <<'PY'
import sys
import tkinter
import PIL
import matplotlib
from PIL import features

print("Python", sys.version.split()[0])
print("Tk", tkinter.TkVersion)
print("Pillow", PIL.__version__)
print("Matplotlib", matplotlib.__version__)
print("RAQM", features.check("raqm"))
PY
deactivate
```

RAQM က `True` ဖြစ်ပြီး version တွေက အပေါ်က စာရင်းနဲ့ ကိုက်ညီရင် setup ပြီးပါပြီ။

## $\color{red}{\text{Virtual Environment သိမ်းဆည်းခြင်း}}$

- `scripts/.venv` ရဲ့ contents အားလုံးကို `.gitignore` မှာ ထည့်ထားပါတယ်။
- `scripts/.venv/.gitkeep` ကိုသာ git ထဲ ထည့်နိုင်အောင် exception ထားထားပါတယ်။
- `.venv` ကို commit မလုပ်ပါနဲ့။ လိုအပ်ရင် `scripts/requirements.txt` ကနေ ပြန်ဖန်တီးပါ။
- နောက်ပိုင်း AppImage တည်ဆောက်တဲ့အခါ ဒီ exact versions နဲ့ `scripts/.venv` ကို build environment အတွက် အခြေခံအဖြစ် သုံးပါမယ်။
