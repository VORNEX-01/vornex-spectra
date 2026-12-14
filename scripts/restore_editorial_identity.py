from pathlib import Path
p=Path('frontend/src/Identity.css')
s=p.read_text(encoding='utf-8-sig')
css="""

/* Editorial identity layer: deliberately replaces the earlier neon/glass treatment */
:root{--vx-bg:#0a1018;--vx-panel:#101a26;--vx-panel-2:#121e2b;--vx-line:#293b4e;--vx-blue:#4c91ce;--vx-cyan:#69aee4;--vx-white:#e8eef5;--vx-muted:#91a1b2;--vx-glow:transparent}
html,body,#root,body{background:#0a1018!important;color:#e8eef5}
body{background:#0a1018!important}
.app-shell{background:#0a1018!important;color:#e8eef5}
.app-shell:before,.app-shell:after,.topbar:after{display:none!important}
.sidebar{background:#0b111a!important;border-left:1px solid #263647!important;box-shadow:none!important;backdrop-filter:none!important}
.brand-logo,.profile-avatar,.user-avatar{background:#17283a!important;border:1px solid #34516d!important;box-shadow:none!important}
.brand-logo span,.online-dot,.status-dot{background:#6caee4!important;box-shadow:none!important}
.new-chat,.nav-active,.privacy{background:#132235!important;border:1px solid #2b435b!important;box-shadow:none!important}
.new-chat:hover,.nav-active:hover,.nav-secondary:hover{background:#192c40!important;border-color:#45627e!important;box-shadow:none!important}
.main-panel{background:#0a1018!important}
.topbar{background:#0b121c!important;border-bottom:1px solid #263647!important;box-shadow:none!important;backdrop-filter:none!important}
.core-sphere,.core-orbit,.spark{box-shadow:none!important}
.core-sphere{background:#172b40!important}
.eyebrow{color:#8eabc7!important}
.welcome h1{color:#edf2f7!important;text-shadow:none!important}
.welcome h1 em{background:none!important;color:#76b5e8!important;-webkit-text-fill-color:#76b5e8!important}
.welcome-description,.capabilities{color:#9aaabd!important}
.capabilities i{background:#6caee4!important;box-shadow:none!important}
.starter-grid button{background:#101a26!important;border:1px solid #293b4e!important;box-shadow:none!important}
.starter-grid button:hover{transform:none!important;background:#152334!important;border-color:#42617e!important;box-shadow:none!important}
.starter-icon{background:#172b40!important;border:1px solid #304b66!important;color:#8dc2ef!important}
.starter-copy b{color:#e5edf5!important}.starter-copy small{color:#91a1b2!important}
.starter-grid button>i{color:#78b5e8!important}
.message-avatar{background:#172b40!important;border:1px solid #304b66!important;box-shadow:none!important}
.message-label{color:#8abbe7!important}
.message-text{color:#dce5ef!important}
.model-picker{background:#101a26!important;border:1px solid #2b4056!important;box-shadow:none!important}
.model-picker:hover,.model-picker.open{background:#152334!important;border-color:#42617e!important;box-shadow:none!important}
.model-menu{background:#101a26!important;border:1px solid #2b4056!important;box-shadow:0 18px 48px #0009!important}
.composer{background:#101a26!important;border:1px solid #2b4056!important;box-shadow:none!important}
.composer:focus-within{border-color:#527da4!important;box-shadow:0 0 0 2px #527da422!important}
.composer button,.send-button,.attach-button{box-shadow:none!important}
.welcome-url-tool{background:#101a26!important;border:1px solid #2b4056!important;box-shadow:none!important}
.welcome-url-input input{background:#09131d!important;border-color:#304359!important}
.spectra-toast{box-shadow:0 8px 28px #0008!important}
@media(prefers-reduced-motion:no-preference){.starter-grid button,.new-chat,.nav-active{transition:background .16s,border-color .16s,color .16s!important}}
"""
if 'Editorial identity layer: deliberately replaces' not in s: p.write_text(s+'\n'+css,encoding='utf-8')
print('Applied restrained editorial overrides.')
