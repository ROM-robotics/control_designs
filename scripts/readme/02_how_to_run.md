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
- `F11` နဲ့ full screen ဝင်/ထွက် လုပ်နိုင်ပါတယ်။ `Esc` နဲ့ full screen ထွက်နိုင်ပါတယ်။
- Tab တစ်ခုချင်းစီအလိုက် ဘယ်ဘက် INPUT card နဲ့ ညာဘက် RESULTS table ပြောင်းလဲပါတယ် —
  - **MCU** — Motor time constant `τ` (ms) ထည့်ပါ။ Results table မှာ Motor bandwidth, Usable sample frequency (10×–20× f_BW), Max sample frequency, Sample period range နဲ့ Debug log frequency တို့ကို ပြပါတယ်။ `Max sample frequency` ကို အခြေခံပြီး ဘယ်အပိုင်းအခြားကို သုံးမလဲ ဆုံးဖြတ်နိုင်ပါတယ်။
  - **UART / USB** — User သုံးမည့် sample frequency `f_s` (Hz) ကိုသာ ထည့်ပါ။ ဥပမာ `100`။ Results table မှာ Protocol 2 (PC 32 B + MCU 72 B, 8N1, 20% reserve + 1 ms overhead) အရ လိုအပ်သော minimum baud, recommended standard baud, recommended control rate, max supported frequency, cycle budget usage နဲ့ data/handshake timeout အကြံပြုချက်များကို ပြပါတယ်။ ဒီ tab မှာ motor bandwidth မလိုအပ်ပါ။
  - **ROS 2 Control** — Sample frequency `f_s` (Hz) ကို ထည့်ပါ။ Results table မှာ `controller_manager.update_rate`, recommended baud rate, max child publish rate နဲ့ JSB / odom / cmd_vel နှင့် GPIO IO/power/safety/IMU publish rate caps များကို ပြပါတယ်။
  - **Navigation** — Input မလိုအပ်ပါ။ Fixed outer-loop guideline ဖြစ်တဲ့ 5–20 Hz range, 10 Hz recommended rate, 20 Hz max rate နဲ့ controller_manager coupling ကို table နဲ့ ပြပါတယ်။
- Input box ကို နှိပ်ပြီး စာရိုက်နိုင်ပါတယ်။ `Calculate` button သို့မဟုတ် Enter နှိပ်ခြင်းအပြင် စာရိုက်နေစဉ်လည်း table က အလိုအလျောက် update ဖြစ်ပါတယ်။
- `τ` နဲ့ sample frequency `f_s` တို့ကို သီးခြား သိမ်းထားပြီး tab ပြန်ပြောင်းလျှင် သက်ဆိုင်ရာ input ကို ပြန်ပြပါတယ်။ Resize လုပ်ပြီးနောက်လည်း active tab, input value နဲ့ focus ကို ထိန်းထားပါတယ်။
- `Checklist` button က MCU tab မှာ τ မထည့်မီ စစ်ဆေးရမည့် အချက်များကို ဖွင့်ပြပါတယ်။

## $\color{red}{\text{ဥပမာဖြင့် စစ်ဆေးခြင်း}}$

**MCU tab — `τ = 50 ms`**

- Motor bandwidth f_BW — ခန့်မှန်း `3.183 Hz`
- Usable sample frequency — ခန့်မှန်း `31.8–63.7 Hz`
- Max sample frequency — ခန့်မှန်း `63.66 Hz`
- Sample period range — ခန့်မှန်း `15.71–31.42 ms`

**UART / USB tab — sample frequency `100 Hz`**

- Required minimum baud — ခန့်မှန်း `148.6 kbps`
- Recommended baud rate — `230400 bps`
- Recommended control rate — `100.0 Hz`
- Max supported frequency — ခန့်မှန်း `145.1 Hz`
- Cycle budget usage — `55.1%` (`5.514 / 10.000 ms`, slack `4.486 ms`)

**ROS 2 Control tab — sample frequency `100 Hz`**

- Controller update rate — `100.0 Hz`
- Recommended baud rate — `230400 bps`
- Max child publish rate — `≤ 100.0 Hz`
- JSB / odom / cmd_vel — `≤ 50.00 Hz`
- GPIO IO / power / safety / IMU — `≤ 1.000 Hz` / `≤ 1.000 Hz` / `≤ 10.00 Hz` / `≤ 100.0 Hz`

**Sample frequency ကြီးလွန်းလျှင် — ဥပမာ `500 Hz`**

- Required minimum baud — ခန့်မှန်း `1.73 Mbps`
- Recommended baud rate — `— bps` (max standard `921600 bps` ထက် လိုအပ်သည်)
- Recommended control rate — `≤ 375.9 Hz`
- Max supported frequency — ခန့်မှန်း `375.9 Hz` (warning tone ဖြင့် ပြသည်)

## $\color{red}{\text{ပြဿနာရှိရင်}}$

- `ModuleNotFoundError` ဖြစ်ရင် `source scripts/.venv/bin/activate` လုပ်ပြီး `scripts/requirements.txt` ကို install ပြန်လုပ်ပါ။
- `No module named tkinter` ဖြစ်ရင် `sudo apt install python3-tk` ကို run ပါ။
- Myanmar စာသား မပြည့်မစုံဖြစ်ရင် `scripts/.venv` ထဲက Pillow ရဲ့ RAQM support ကို `01_setup.md` အတိုင်း စစ်ပါ။
