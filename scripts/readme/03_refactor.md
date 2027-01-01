# $\color{#00c853}{\text{Refactor နှင့် AppImage အတွက် မှတ်တမ်း}}$

ဒီစာတမ်းက လက်ရှိ app ရဲ့ module ဖွဲ့စည်းပုံ၊ UI နဲ့ input အတွက် ပြင်ဆင်ထားတာတွေနဲ့ နောက်ပိုင်း AppImage အဖြစ် တည်ဆောက်ဖို့ လုပ်ဆောင်ရမည့်အဆင့်တွေကို မှတ်တမ်းတင်ထားပါတယ်။

## $\color{red}{\text{လက်ရှိ Module ဖွဲ့စည်းပုံ}}$

`scripts/control_designer_app.py` က entry point အနေနဲ့သာ ကျန်ရှိပြီး app code အားလုံးကို `scripts/bw_frequency_app/` package ထဲမှာ ခွဲထားပါတယ်။

- `core/frequency_math.py` — first-order motor bandwidth, sampling range, debug frequency target နဲ့ period တွက်ချက်မှု များ
- `core/sample_frequency_input.py` — sample frequency `f_s` input ကို parse လုပ်ခြင်းနဲ့ validation
- `core/uart_link_math.py` — Protocol 2 UART/USB wire timing, minimum required baud, standard baud selection, full-coverage link capacity နဲ့ budget တွက်ချက်မှု
- `core/ros2_control_frequency_math.py` — `controller_manager.update_rate` နှင့် child publish rate cap (JSB / odom / cmd_vel / GPIO) တွက်ချက်မှု
- `core/tau_input.py` — `τ` input ကို parse လုပ်ခြင်းနဲ့ validation
- `core/frequency_formatting.py` — frequency/range/period/data-rate ကို ဖတ်ရလွယ်တဲ့ စာသားအဖြစ် format လုပ်ခြင်း
- `core/frequency_analysis.py` — tab တစ်ခုချင်းအတွက် math, formatting နဲ့ recommendation table row များကို ပေါင်းစပ်တွက်ချက်ခြင်း
- `config/color_profile_5.py` — color profile 5 palette
- `config/layout_constants.py` — design dimension နဲ့ background render limit များ
- `config/app_content.py` — checklist စာသား, pipeline tab များ, tab အလိုက် input spec များ, table column title များနဲ့ placeholder table row များ
- `layout/responsive_layout.py` — `compute_main_layout`, results table bounds နဲ့ responsive scale helper များ
- `rendering/asset_paths.py` — bundled Myanmar font နဲ့ fallback font path ရှာခြင်း
- `rendering/color_utils.py` — hex/RGB color ပြောင်းခြင်းနဲ့ color blend
- `rendering/pil_text.py` — RAQM font run ခွဲပြီး Myanmar/Latin mixed text render လုပ်ခြင်း (measurement cache ပါ)
- `rendering/latex_renderer.py` — matplotlib `Agg` နဲ့ LaTeX equation ကို RGBA image ဖန်တီးခြင်း (လက်ရှိ result table မှာ formula မပြသလို့ UI က မခေါ်ပါ)
- `rendering/rounded_panels.py` — rounded panel image ဖန်တီးခြင်း
- `rendering/background_scene.py` — profile 5 gradient, glow, frosted glass နဲ့ card layer များ ပေါင်းစပ်ခြင်း
- `ui/background_provider.py` — background ကို ကြီးမားတဲ့ resolution မှာ ထပ်မဆွဲဘဲ cache လုပ်ပြီး လိုအပ်တဲ့ size ပြန်ချဲ့ခြင်း
- `ui/canvas_text.py` — text, LaTeX helper နဲ့ rounded panel ကို canvas ပေါ်တင်ခြင်း/render cache
- `ui/canvas_buttons.py` — hover effect နဲ့ item tags ပါတဲ့ canvas button
- `ui/input_card.py` — tab-aware input card (`τ` input, sample frequency input, Navigation guide)
- `ui/results_card.py` — column header ပါ recommendation table frame နဲ့ rows များ
- `ui/result_updates.py` — active tab input ကို parse လုပ်ပြီး table cells/status update လုပ်ခြင်း, placeholder reset နှင့် cell vertical centering
- `ui/tab_bar.py` — pipeline tab bar, active tab description နှင့် tab selection callback
- `ui/header_footer.py` — title, subtitle နှင့် footer
- `ui/checklist_dialog.py` — checklist dialog, scroll နှင့် custom scrollbar
- `ui/window_controls.py` — window centering, fullscreen toggle နှင့် root window configuration
- `ui/main_window.py` — main window တည်ဆောက်ခြင်း, tab content partial rebuild, debounce resize, focus ထိန်းခြင်းနှင့် app entry point

## $\color{red}{\text{UI နဲ့ Input အတွက် ပြင်ဆင်ထားချက်များ}}$

- Input card ကို active tab အလိုက် ပြောင်းပါတယ် — MCU tab တွင် `τ` (ms), UART/USB နှင့် ROS 2 Control tab များတွင် sample frequency `f_s` (Hz), Navigation tab တွင် input မလိုအပ်သော guide card ကို ပြပါတယ်။
- `τ` variable နှင့် sample frequency variable ကို သီးခြား သိမ်းထားပြီး tab ပြောင်းလျှင် သက်ဆိုင်ရာ entry ကို ပြန်ချိတ်ပေးပါတယ်။ UART/USB နှင့် ROS 2 Control tab နှစ်ခုက sample frequency တစ်ခုတည်းကို မျှသုံးပါတယ်။
- Tab ပြောင်းလျှင် background/header/tab bar ကို မပြန်ဆွဲဘဲ `tab_content` tag ပါ input card နှင့် results table ကိုသာ ဖျက်ပြီး အသစ်ပြန်ဆောက်ပါတယ်။ ဒါကြောင့် tab switch မြန်ဆန်ပါတယ်။
- Results ကို formula card ၃ ခုအစား ၃ column (`PARAMETER`, `RECOMMENDATION`, `NOTE`) ပါ table အဖြစ် ပြပါတယ်။ ရွေးထားတဲ့ tab အလိုက် row count (MCU 5, UART/USB 7, ROS 2 Control 8, Navigation 4) နှင့် row height ကို table bounds အတွင်း အလိုအလျောက် ချိန်ညှိပါတယ်။
- Recommended baud/frequency row များကို accent yellow bar/value ဖြင့်လည်းကောင်း warning row များကို orange bar/value ဖြင့်လည်းကောင်း ပြပါတယ်။
- UART/USB နှင့် ROS 2 Control တွက်ချက်မှု algorithm များကို UI code ထဲ မထည့်ဘဲ `core/uart_link_math.py`, `core/ros2_control_frequency_math.py`, `core/sample_frequency_input.py` module များအဖြစ် သီးခြားခွဲထားပါတယ်။ `frequency_analysis.py` က table row စာသားများအဖြစ် format လုပ်ပါတယ်။
- Input card ကို card အမြင့်အတွင်း အံဝင်အောင် metric များကို လိုအပ်သလို အနည်းငယ် compress လုပ်ပြီး status message ကို card အောက်ခြေမှာ bottom-anchor လုပ်ထားပါတယ်။
- App ဖွင့်ပြီး ခဏမှာ entry ကို အလိုအလျောက် focus လုပ်ထားပြီး resize/tab switch ပြီးနောက်လည်း entry focus နှင့် cursor နေရာကို ပြန်ထိန်းထားပါတယ်။
- Resize ကို 120 ms debounce လုပ်ထားပြီး size မပြောင်းရင် ပြန် rebuild မလုပ်ပါ။ Background image ကို cache လုပ်ထားတာကြောင့် resize/rebuild မြန်ပါတယ်။
- Tab bar မှာ ရွေးထားတဲ့ tab ကို resize လုပ်ပြီးနောက်လည်း ပြန်မပြောင်းသွားအောင် ထိန်းထားပါတယ်။

## $\color{red}{\text{စမ်းသပ်ထားချက်များ}}$

- `scripts/.venv/bin/python scripts/control_designer_app.py` ကို run ပြီး error မရှိဘဲ full screen ပွင့်ခြင်း
- App ဖွင့်ပြီး entry ကို အလိုအလျောက် focus ရခြင်းနှင့် `τ`/`f_s` စာရိုက်လို့ရခြင်း
- Invalid input ထည့်လျှင် table ပြန် reset ဖြစ်ပြီး status message ပြခြင်း
- Resize လုပ်ပြီးနောက် focus, cursor value, active tab နှင့် input value ထိန်းထားခြင်း
- 900×580, 1180×760, 1600×900 size များတွင် placeholder/normal/extreme values အားလုံးအတွက် table cell text များ row bounds နှင့် card bounds အတွင်း နေရာချထားနိုင်ပြီး cell overlap/overflow မရှိခြင်း
- `τ = 50 ms` ထည့်ပြီး MCU table တွင် `3.183 Hz`, `31.8–63.7 Hz`, `63.66 Hz`, `15.71–31.42 ms` ရခြင်း
- `f_s = 100 Hz` ထည့်ပြီး UART/USB table တွင် `148.6 kbps`, `230400 bps`, `100.0 Hz`, `145.1 Hz`, `55.1%` ရခြင်း; ROS 2 Control table တွင် `100.0 Hz`, `230400 bps`, `≤ 100.0 Hz` နှင့် GPIO IO/power/safety/IMU child caps များ ရခြင်း
- `f_s = 500 Hz` ထည့်ပြီး standard baud မလုံလောက်တဲ့ warning row များနှင့် `≤ 375.9 Hz` အကြံပြုချက် ပေါ်ခြင်း
- Checklist dialog ဖွင့်/ပိတ်ခြင်းနှင့် scrollbar အလုပ်လုပ်ခြင်း

## $\color{red}{\text{AppImage အတွက် လိုအပ်ချက်များ}}$

- Exact Python dependencies ကို `scripts/requirements.txt` မှာ pin ထားပြီးဖြစ်ပါတယ်။
- `scripts/.venv` ကို local run နဲ့ build environment အတွက် အသုံးပြုပါ။ `.venv` contents ကို git commit မလုပ်ပါနဲ့။ `scripts/.venv/.gitkeep` ကိုသာ ထိန်းထားပါ။
- AppImage ထဲမှာ bundled font ဖြစ်တဲ့ `scripts/assets/fonts` ကို မဖြစ်မနေ ထည့်ရပါမယ်။
- Pillow ရဲ့ RAQM support နဲ့ Tk/Tcl runtime libraries တွေကို AppImage ထဲမှာ ပါဝင်အောင် စစ်ဆေးရပါမယ်။
- Matplotlib backend က `Agg` ဖြစ်လို့ GUI backend မလိုအပ်ပါ။ ဒါပေမဲ့ matplotlib data files နဲ့ font cache ကို packaging လုပ်ရပါမယ်။
- `bw_frequency_app` package နဲ့ `scripts/assets` ကို AppImage ထဲမှာ entry script နဲ့အတူ ပါဝင်အောင် packaging လုပ်ရပါမယ်။ `asset_paths.py` က `Path(__file__)` အခြေခံပြီး asset ရှာတာကြောင့် PyInstaller/python-appimage ထဲမှာ path ကို စစ်ဆေးရပါမယ်။
- AppImage တည်ဆောက်တဲ့အခါ repo root ရဲ့ `.docker` directory နဲ့ build script များကို နောက်ပိုင်း ထည့်သွင်းရပါမယ်။ Build output ကို `build/` ထဲ ထုတ်ပါမယ်။

## $\color{red}{\text{နောက်ထပ် AppImage အဆင့်များ}}$

1. **Packaging အဆင့်** — PyInstaller သို့မဟုတ် python-appimage ကို Docker container ထဲမှာ run ပြီး AppImage ထုတ်ရန်။ Docker build ကို user id 1000 `mr_robot` နဲ့ လုပ်ရမည်ဖြစ်ပြီး build artifact များကို `repo_root/build` ထဲ ထုတ်ရမည်။
2. **Runtime resource စစ်ဆေးခြင်း** — AppImage ထဲက run ချိန်မှာ Myanmar font, matplotlib font/data နဲ့ icon/asset path များ မှန်ကန်စွာ ရနိုင်မရန် စစ်ရန်။
3. **စမ်းသပ်ခြင်း** — AppImage ကို run ပြီး full screen, Myanmar text, table rendering, checklist dialog နဲ့ resize အလုပ်လုပ်မှုကို စစ်ဆေးရန်။

## $\color{red}{\text{လက်ရှိ အခြေအနေ}}$

- Monolithic script ကို calculation module နဲ့ UI module များအဖြစ် ခွဲထုတ်ပြီးဖြစ်ပါတယ်။
- Tab အလိုက် input card နဲ့ recommendation table များ၊ Protocol 2 UART/USB calculation နှင့် ROS 2 control/child rate calculation များကို သီးခြား core module များဖြင့် အကောင်အထည်ဖော်ပြီးဖြစ်ပါတယ်။
- `scripts/requirements.txt` နဲ့ `scripts/.venv` ကို တည်ဆောက်ပြီးဖြစ်ပါတယ်။
- AppImage build script များကို နောက်အဆင့်မှာ ထည့်သွင်းရန် ကျန်ရှိပါတယ်။

References:

- [Setup လုပ်နည်း](01_setup.md)
- [App ကို Run နည်း](02_how_to_run.md)
- [လိုအပ်သော pip packages](../requirements.txt)
- [Docker နဲ့ AppImage စည်းမျဉ်းများ](../../rom_dynamics_rules/.rom_dynamics_rules/rules/06_docker_and_appimage_rules.md)
