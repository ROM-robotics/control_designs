# $\color{#00c853}{\text{Refactor နှင့် AppImage အတွက် မှတ်တမ်း}}$

ဒီစာတမ်းက လက်ရှိ app ရဲ့ module ဖွဲ့စည်းပုံ၊ UI နဲ့ input အတွက် ပြင်ဆင်ထားတာတွေနဲ့ နောက်ပိုင်း AppImage အဖြစ် တည်ဆောက်ဖို့ လုပ်ဆောင်ရမည့်အဆင့်တွေကို မှတ်တမ်းတင်ထားပါတယ်။

## $\color{red}{\text{လက်ရှိ Module ဖွဲ့စည်းပုံ}}$

`scripts/01_bw_frequency_to_sampling_frequency.py` က entry point အနေနဲ့သာ ကျန်ရှိပြီး app code အားလုံးကို `scripts/bw_frequency_app/` package ထဲမှာ ခွဲထားပါတယ်။

- `core/frequency_math.py` — first-order motor bandwidth, sampling range, debug frequency target နဲ့ period တွက်ချက်မှု များ
- `core/tau_input.py` — `τ` input ကို parse လုပ်ခြင်းနဲ့ validation
- `core/frequency_formatting.py` — frequency/period ကို ဖတ်ရလွယ်တဲ့ စာသားအဖြစ် format လုပ်ခြင်း
- `core/frequency_analysis.py` — math, formatting နဲ့ result row စာသားများကို ပေါင်းစပ်တွက်ချက်ခြင်း
- `config/color_profile_5.py` — color profile 5 palette
- `config/layout_constants.py` — design dimension နဲ့ background render limit များ
- `config/app_content.py` — checklist စာသား, pipeline tab များ, formula များနဲ့ placeholder result များ
- `layout/responsive_layout.py` — `compute_main_layout`, result row bounds နဲ့ responsive scale helper များ
- `rendering/asset_paths.py` — bundled Myanmar font နဲ့ fallback font path ရှာခြင်း
- `rendering/color_utils.py` — hex/RGB color ပြောင်းခြင်းနဲ့ color blend
- `rendering/pil_text.py` — RAQM font run ခွဲပြီး Myanmar/Latin mixed text render လုပ်ခြင်း (measurement cache ပါ)
- `rendering/latex_renderer.py` — matplotlib `Agg` နဲ့ LaTeX equation ကို RGBA image ဖန်တီးခြင်း
- `rendering/rounded_panels.py` — rounded panel image ဖန်တီးခြင်း
- `rendering/background_scene.py` — profile 5 gradient, glow, frosted glass နဲ့ card/row layer များ ပေါင်းစပ်ခြင်း
- `ui/background_provider.py` — background ကို ကြီးမားတဲ့ resolution မှာ ထပ်မဆွဲဘဲ cache လုပ်ပြီး လိုအပ်တဲ့ size ပြန်ချဲ့ခြင်း
- `ui/canvas_text.py` — text, LaTeX နဲ့ rounded panel ကို canvas ပေါ်တင်ခြင်း/render cache
- `ui/canvas_buttons.py` — hover effect ပါတဲ့ canvas button
- `ui/input_card.py` — `τ` input field နဲ့ Calculate/Checklist button
- `ui/results_card.py` — result row များနဲ့ formula များ
- `ui/result_updates.py` — input ပြောင်းလဲချိန် result/status update လုပ်ခြင်း
- `ui/tab_bar.py` — pipeline tab bar နဲ့ active tab description
- `ui/header_footer.py` — title, subtitle နဲ့ footer
- `ui/checklist_dialog.py` — checklist dialog, scroll နဲ့ custom scrollbar
- `ui/window_controls.py` — window centering, fullscreen toggle နဲ့ root window configuration
- `ui/main_window.py` — main window တည်ဆောက်ခြင်း, debounce resize, focus ထိန်းခြင်းနဲ့ app entry point

## $\color{red}{\text{UI နဲ့ Input အတွက် ပြင်ဆင်ထားချက်များ}}$

- `τ` input field ကို focus ရပြီး စာရိုက်လို့ရအောင် input box ရဲ့ ကျန်နေတဲ့ နေရာတစ်ခုလုံးကို entry widget နဲ့ ဖုံးထားပါတယ်။ `τ =` label နဲ့ `ms` label ပေါ်ကို နှိပ်လည်း entry ကို focus လုပ်ပါတယ်။
- App ဖွင့်ပြီး ခဏမှာ `τ` entry ကို အလိုအလျောက် focus လုပ်ထားတာကြောင့် ချက်ချင်း စာရိုက်လို့ရပါတယ်။
- Resize လုပ်ချိန် entry widget အသစ်ပြန်ဆောက်ရင်လည်း focus နဲ့ cursor နေရာကို ပြန်ထိန်းထားပါတယ်။
- Resize ကို 120 ms debounce လုပ်ထားပြီး size မပြောင်းရင် ပြန် rebuild မလုပ်ပါ။
- Background image ကို render size ကန့်သတ်ပြီး cache လုပ်တာကြောင့် resize/rebuild ပိုမြန်ပါတယ်။ မျက်နှာပြင် 3840×2400 မှာ background render က ခန့်မှန်း 0.5 စက္ကန့်ဝန်းကျင်ဖြစ်ပြီး 1080p မှာ ခန့်မှန်း 0.4 စက္ကန့်ဝန်းကျင်၊ 1366×768 မှာ ခန့်မှန်း 0.2 စက္ကန့်ဝန်းကျင်ပါ။
- Blur လုပ်ရတဲ့ background layer များကို ပိုသေးတဲ့ resolution မှာ render လုပ်ပြီး ပြန်ချဲ့တာကြောင့် မြန်ပြီး မူရင်း frosted look ကို ထိန်းထားပါတယ်။
- Checklist content ကို opaque RGB image အဖြစ် ပြင်ဆင်ပြီးမှ Tk photo အဖြစ်ပြောင်းတာကြောင့် dialog ဖွင့်ချိန် များစွာမြန်လာပါတယ်။
- Tab bar မှာ ရွေးထားတဲ့ tab ကို resize လုပ်ပြီးနောက်လည်း ပြန်မပြောင်းသွားအောင် ထိန်းထားပါတယ်။
- Myanmar/Latin text measurement ကို cache လုပ်ထားတာကြောင့် စာရိုက်နေစဉ် result update ပိုမြန်ပါတယ်။

## $\color{red}{\text{စမ်းသပ်ထားချက်များ}}$

- `scripts/.venv/bin/python scripts/01_bw_frequency_to_sampling_frequency.py` ကို run ပြီး error မရှိဘဲ full screen ပွင့်ခြင်း
- App ဖွင့်ပြီး `τ` entry ကို အလိုအလျောက် focus ရခြင်းနဲ့ `12.5` စာရိုက်လို့ရခြင်း
- Input box ပေါ်နှိပ်လျှင် entry focus ပြန်ရခြင်း၊ မမှန်တဲ့ input ထည့်လျှင် result ပြန် reset ဖြစ်ခြင်း
- Resize လုပ်ပြီးနောက် focus, cursor value နဲ့ active tab ထိန်းထားခြင်း
- 1024×768, 1366×768, 1536×864, 1920×1080, 3840×2400 size များမှာ layout rebuild လုပ်ပြီး entry/result/tab များ ပေါ်ခြင်း
- Checklist dialog ဖွင့်/ပိတ်ခြင်းနဲ့ scrollbar အလုပ်လုပ်ခြင်း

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
3. **စမ်းသပ်ခြင်း** — AppImage ကို run ပြီး full screen, Myanmar text, formula rendering, checklist dialog နဲ့ resize အလုပ်လုပ်မှုကို စစ်ဆေးရန်။

## $\color{red}{\text{လက်ရှိ အခြေအနေ}}$

- Monolithic script ကို calculation module နဲ့ UI module များအဖြစ် ခွဲထုတ်ပြီးဖြစ်ပါတယ်။
- Input focus/typing ပြဿနာ၊ dialog ဖွင့်ရာမှာ နှေးတာနဲ့ resize/typing update နှေးတာကို ပြင်ဆင်ပြီးဖြစ်ပါတယ်။
- `scripts/requirements.txt` နဲ့ `scripts/.venv` ကို တည်ဆောက်ပြီးဖြစ်ပါတယ်။
- AppImage build script များကို နောက်အဆင့်မှာ ထည့်သွင်းရန် ကျန်ရှိပါတယ်။

References:

- [Setup လုပ်နည်း](01_setup.md)
- [App ကို Run နည်း](02_how_to_run.md)
- [လိုအပ်သော pip packages](../requirements.txt)
- [Docker နဲ့ AppImage စည်းမျဉ်းများ](../../rom_dynamics_rules/.rom_dynamics_rules/rules/06_docker_and_appimage_rules.md)
