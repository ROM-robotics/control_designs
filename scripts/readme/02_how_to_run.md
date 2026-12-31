# $\color{#00c853}{\text{App ကို Run နည်း}}$

ဒီစာတမ်းက GUI app ကို virtual environment ထဲကနေ run ပုံနဲ့ အသုံးပြုပုံကို ရှင်းပြထားပါတယ်။

## $\color{red}{\text{GUI Run ခြင်း}}$

```bash
# GUI
cd /home/mr_robot/Desktop/control_designs
source scripts/.venv/bin/activate
export PYTHONPATH=""
python3 scripts/control_designer_app.py
deactivate
```

ဒီ script က output file မထုတ်လုပ်တဲ့အတွက် `clear_outputs_directory` အဆင့် မလိုအပ်ပါ။ GUI မဟုတ်တဲ့ CLI mode သို့မဟုတ် test mode လက်ရှိမရှိပါ။

## $\color{red}{\text{Desktop Icon ဖြင့် ဖွင့်ခြင်း}}$

Desktop ပေါ်ရှိ `Control Designer` icon ကို double-click လုပ်ပြီး app ကို ဖွင့်နိုင်ပါတယ်။ Launcher ဖိုင်မှာ `~/Desktop/control_designer_app.desktop` ဖြစ်ပြီး icon အတွက် `images/icon.jpeg` ကို အသုံးပြုထားပါတယ်။ App ရဲ့ window title bar icon မှာလည်း ထို icon ကို တင်ထားပါတယ်။

## $\color{red}{\text{App အသုံးပြုပုံ}}$

- App ဖွင့်ချင်းဖွင့်ချင်း full screen နဲ့ ပွင့်ပါမယ်။
- `F11` နဲ့ full screen ဝင်/ထွက် လုပ်နိုင်ပါတယ်။
- `Esc` နဲ့ full screen ထွက်နိုင်ပါတယ်။
- ဘယ်ဘက် INPUT card ထဲမှာ motor time constant `τ` ကို ms နဲ့ ထည့်ပါ။ App ဖွင့်ပြီးချင်း `τ` entry ကို focus လုပ်ထားပြီး input box ရဲ့ နေရာတစ်ခုလုံးကို နှိပ်လည်း စာရိုက်လို့ရပါတယ်။
- `Calculate Frequencies` ကို နှိပ်ခြင်း သို့မဟုတ် Enter နှိပ်ခြင်းဖြင့် တွက်ချက်နိုင်ပါတယ်။ စာရိုက်နေစဉ်လည်း အလိုအလျောက် update ဖြစ်ပါတယ်။
- ညာဘက် RESULTS card မှာ Motor Bandwidth, Suggested Sampling Frequency နဲ့ Debug Log Frequency တို့ကို ပြပါတယ်။
- `Checklist` button က τ မထည့်မီ စစ်ဆေးရမည့် အချက်များကို ဖွင့်ပြပါတယ်။

## $\color{red}{\text{ဥပမာဖြင့် စစ်ဆေးခြင်း}}$

`τ = 50 ms` ထည့်ပြီး အောက်ပါတန်ဖိုးများ ပေါ်လာသင့်ပါတယ်။

- Motor Bandwidth — ခန့်မှန်း 3.183 Hz
- Suggested Sampling Frequency — ခန့်မှန်း 63.66 Hz
- Debug Log Frequency — ခန့်မှန်း 63.66 Hz

## $\color{red}{\text{ပြဿနာရှိရင်}}$

- `ModuleNotFoundError` ဖြစ်ရင် `source scripts/.venv/bin/activate` လုပ်ပြီး `scripts/requirements.txt` ကို install ပြန်လုပ်ပါ။
- `No module named tkinter` ဖြစ်ရင် `sudo apt install python3-tk` ကို run ပါ။
- Myanmar စာသား မပြည့်မစုံဖြစ်ရင် `scripts/.venv` ထဲက Pillow ရဲ့ RAQM support ကို `01_setup.md` အတိုင်း စစ်ပါ။
