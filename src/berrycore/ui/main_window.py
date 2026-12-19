"""Responsive square-display BerryCore application window."""
import math, time
from collections import deque
import os, shutil, sys
from pathlib import Path
from PyQt5.QtWidgets import (QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QStackedWidget,QGridLayout,QScrollArea,QButtonGroup,QMessageBox,QCheckBox)
from PyQt5.QtCore import Qt,QTimer,QProcess
from PyQt5.QtGui import QPixmap
from .theme import STYLESHEET, ACTIVE, MUTED
from .widgets.gauges import CircularGauge,SegmentedProgressBar
from .widgets.panels import HudPanel
from .widgets.charts import SparklineChart
from ..core.worker import MonitorWorker
from ..monitors.fan import set_fan_mode, restore_fan_mode
from .widgets.fan_modes import FanModeButton
from ..config.settings import load_settings, save_settings

def fmt_bytes(n):
    if n is None: return 'N/A'
    units=['B','KB','MB','GB','TB']; v=float(n)
    for u in units:
        if v<1024 or u=='TB': return f'{v:.1f} {u}'
        v/=1024

class MainWindow(QMainWindow):
    tabs=['OVERVIEW','HARDWARE','NETWORK','STORAGE','SYSTEM','APPS']
    def __init__(self, demo=False, fullscreen=False, interval=1.0):
        super().__init__(); self.demo=demo; self.started=time.monotonic(); self.data={}; self.cpu_hist=deque(maxlen=60); self.net_hist=deque(maxlen=60)
        self.setWindowTitle('BerryCore'); self.setMinimumSize(540,600); self.resize(720,720); self.setStyleSheet(STYLESHEET)
        root=QWidget(); self.setCentralWidget(root); outer=QVBoxLayout(root); outer.setContentsMargins(14,8,14,8); outer.setSpacing(8)
        bar=QHBoxLayout(); logo=QLabel('▰ BERRYCORE'); logo.setStyleSheet(f'color:{ACTIVE};font-size:18px;font-weight:900'); bar.addWidget(logo); bar.addStretch()
        self.demo_tag=QLabel('DEMO' if demo else 'LIVE'); self.demo_tag.setStyleSheet('color:#FFB020;font-weight:bold'); bar.addWidget(self.demo_tag)
        self.clock=QLabel(); self.clock.setStyleSheet('font-family:monospace;font-size:13px;color:#FFFFFF'); bar.addSpacing(12); bar.addWidget(self.clock); outer.addLayout(bar)
        self.pages=QStackedWidget(); outer.addWidget(self.pages,1)
        self.page_labels=[]; self._fan_original_mode=None; self._fan_mode_changed=False; self._fan_initialised=False
        self.ssid_visible=False; self.ssid_buttons=[]; self.settings=load_settings()
        self._build_overview()
        for title in self.tabs[1:]:
            self._build_detail(title)
        nav=QHBoxLayout(); self.nav_buttons=[]
        for i,name in enumerate(self.tabs):
            b=QPushButton(name); b.setMinimumHeight(54); b.setFocusPolicy(Qt.StrongFocus); b.clicked.connect(lambda checked=False,j=i:self.pages.setCurrentIndex(j)); nav.addWidget(b); self.nav_buttons.append(b)
        outer.addLayout(nav); self.pages.currentChanged.connect(self._nav_state); self._nav_state(0)
        self.timer=QTimer(self); self.timer.timeout.connect(self._tick_clock); self.timer.start(1000); self._tick_clock()
        if demo: self.demo_timer=QTimer(self); self.demo_timer.timeout.connect(self._demo_update); self.demo_timer.start(900)
        else:
            self.worker=MonitorWorker(interval,self); self.worker.updated.connect(self.update_data); self.worker.start()
        if fullscreen: self.showFullScreen()
    def _build_overview(self):
        page=QWidget(); v=QVBoxLayout(page); v.setContentsMargins(0,0,0,0); v.setSpacing(8)
        identity=HudPanel('DEVICE IDENTITY'); identity.setMinimumHeight(112); row=QVBoxLayout(identity); row.setContentsMargins(12,30,12,10); row.setSpacing(2)
        self.device_label=QLabel('DETECTING HARDWARE'); self.device_label.setWordWrap(True); self.device_label.setStyleSheet('font-size:19px;font-weight:bold;color:#76FF85')
        self.soc_label=QLabel('SYSTEM / ARM64'); self.soc_label.setWordWrap(True); self.soc_label.setStyleSheet('font-size:14px;color:#829489')
        row.addWidget(self.device_label); row.addWidget(self.soc_label); v.addWidget(identity)
        cpu=HudPanel('CPU TELEMETRY'); cr=QHBoxLayout(cpu); cr.setContentsMargins(12,30,12,10); self.gauge=CircularGauge(); cr.addWidget(self.gauge); cv=QVBoxLayout(); cpu_header=QHBoxLayout()
        self.cpu_icon=QLabel(); cpu_icon_path=Path(__file__).parent/'assets'/'icons'/'cpu-chip.png'; pixmap=QPixmap(str(cpu_icon_path))
        if not pixmap.isNull(): self.cpu_icon.setPixmap(pixmap.scaled(42,42,Qt.KeepAspectRatio,Qt.SmoothTransformation))
        cpu_header.addWidget(self.cpu_icon); self.cpu_model=QLabel('CPU / awaiting telemetry'); self.cpu_model.setWordWrap(True); self.cpu_model.setStyleSheet('font-size:16px;color:#76FF85'); cpu_header.addWidget(self.cpu_model,1); cv.addLayout(cpu_header)
        self.cpu_freq=QLabel('FREQUENCY  N/A'); self.temp=QLabel('THERMAL  N/A'); cv.addWidget(self.cpu_freq); cv.addWidget(self.temp); self.spark=SparklineChart(); cv.addWidget(self.spark); cr.addLayout(cv,1); v.addWidget(cpu,2)
        cards=QGridLayout(); self.card_labels={}
        for idx,(name,key) in enumerate([('MEMORY','memory'),('ROOT STORAGE','storage'),('GPU','gpu'),('SYSTEM','system')]):
            p=HudPanel(name); lay=QVBoxLayout(p); lay.setContentsMargins(12,28,12,8); lab=QLabel('AWAITING DATA'); lab.setStyleSheet('font-family:monospace;font-size:14px'); lay.addWidget(lab); self.card_labels[key]=lab; cards.addWidget(p,idx//2,idx%2)
        v.addLayout(cards,2)
        net=HudPanel('NETWORK LINK'); net.setMinimumHeight(96); nr=QHBoxLayout(net); nr.setContentsMargins(12,30,12,10); self.network_summary=QLabel('NO TELEMETRY'); self.network_summary.setWordWrap(True); nr.addWidget(self.network_summary,1)
        self.overview_ssid_toggle=QPushButton('SHOW SSID'); self.overview_ssid_toggle.setCheckable(True); self.overview_ssid_toggle.setMinimumSize(100,48); self.overview_ssid_toggle.toggled.connect(self._set_ssid_visible); self.ssid_buttons.append(self.overview_ssid_toggle); nr.addWidget(self.overview_ssid_toggle); v.addWidget(net)
        self.pages.addWidget(page)
    def _rows(self,title):
        return {'HARDWARE': [('DEVICE','device.model'),('SoC','device.soc'),('Architecture','device.architecture'),('CPU model','cpu.model'),('Logical / physical cores','cpu.cores'),('CPU frequency','cpu.frequency_mhz'),('Maximum frequency','cpu.maximum_frequency_mhz'),('Temperature','cpu.temperature_c'),('RAM total','memory.total_bytes'),('RAM available','memory.available_bytes'),('Battery','battery.percentage')], 'NETWORK':[('Interfaces','network.interfaces'),('Wi-Fi SSID','network.ssid'),('IPv4','network.ip_address'),('Download','network.download_bps'),('Upload','network.upload_bps'),('Received total','network.received_bytes'),('Transmitted total','network.transmitted_bytes')], 'STORAGE':[('Root filesystem','storage.0.mount'),('Capacity','storage.0.total_bytes'),('Used','storage.0.used_bytes'),('Available','storage.0.available_bytes'),('Utilization','storage.0.usage_percent')], 'SYSTEM':[('Hostname','system.hostname'),('Distribution','system.os'),('Kernel','system.kernel'),('Architecture','system.architecture'),('Uptime','system.uptime_seconds'),('Timestamp','system.timestamp')]}[title]
    def _build_detail(self,title):
        if title == 'APPS':
            self._build_apps_screen(); return
        page=QWidget(); v=QVBoxLayout(page); v.setContentsMargins(0,0,0,0); panel=HudPanel(title+' / LIVE DIAGNOSTICS'); pl=QVBoxLayout(panel); pl.addSpacing(22); scroll=QScrollArea(); scroll.setWidgetResizable(True); inner=QWidget(); grid=QGridLayout(inner); grid.setColumnStretch(1,1); self.page_labels.append((title,grid)); scroll.setWidget(inner); pl.addWidget(scroll,1)
        if title == 'NETWORK':
            self.network_ssid_toggle=QPushButton('SHOW SSID'); self.network_ssid_toggle.setCheckable(True); self.network_ssid_toggle.setMinimumHeight(48); self.network_ssid_toggle.toggled.connect(self._set_ssid_visible); self.ssid_buttons.append(self.network_ssid_toggle); pl.insertWidget(1,self.network_ssid_toggle)
        if title == 'HARDWARE':
            fan_panel=HudPanel('FAN CONTROL / CPU THERMAL'); fan_panel.setMinimumHeight(205)
            fl=QVBoxLayout(fan_panel); fl.setContentsMargins(12,30,12,10); fl.setSpacing(6)
            self.fan_temp_label=QLabel('CPU TEMPERATURE  N/A'); self.fan_temp_label.setStyleSheet('color:#76FF85;font-weight:bold')
            self.fan_label=QLabel('FAN  NOT DETECTED'); self.fan_status=QLabel('Standard Linux hwmon PWM control is required.'); self.fan_status.setWordWrap(True)
            mode_row=QHBoxLayout(); self.fan_mode_group=QButtonGroup(self); self.fan_mode_group.setExclusive(True); self.fan_mode_buttons={}
            for mode in ('SMART','ECO','TURBO'):
                button=FanModeButton(mode); button.setEnabled(False); button.clicked.connect(lambda checked=False,m=mode:self._apply_fan_mode(m)); self.fan_mode_group.addButton(button); self.fan_mode_buttons[mode]=button; mode_row.addWidget(button)
            fl.addWidget(self.fan_temp_label); fl.addWidget(self.fan_label); fl.addLayout(mode_row); fl.addWidget(self.fan_status); pl.addWidget(fan_panel)
        if title == 'SYSTEM':
            time_panel=HudPanel('DATE / TIME'); tl=QVBoxLayout(time_panel); tl.setContentsMargins(12,30,12,12)
            self.system_time_label=QLabel('LOCAL TIME  '+time.strftime('%Y-%m-%d %H:%M:%S')); self.system_time_label.setStyleSheet('font-family:monospace;color:#76FF85;font-size:16px')
            self.time_sync_button=QPushButton('SYNC CLOCK FROM NETWORK'); self.time_sync_button.setMinimumHeight(48); self.time_sync_button.clicked.connect(self._sync_clock)
            self.time_sync_status=QLabel('Uses system authorization if required.'); self.time_sync_status.setWordWrap(True)
            tl.addWidget(self.system_time_label); tl.addWidget(self.time_sync_button); tl.addWidget(self.time_sync_status); pl.addWidget(time_panel)
            startup_panel=HudPanel('STARTUP'); sl=QVBoxLayout(startup_panel); sl.setContentsMargins(12,30,12,12)
            self.autostart_toggle=QCheckBox('Start BerryCore automatically when I log in'); self.autostart_toggle.setMinimumHeight(48); self.autostart_toggle.setChecked(bool(self.settings.get('auto_start',False))); self.autostart_toggle.setEnabled(not self.demo); self.autostart_toggle.toggled.connect(self._set_autostart)
            sl.addWidget(self.autostart_toggle); pl.addWidget(startup_panel)
        v.addWidget(panel); self.pages.addWidget(page)
    def _value(self,key):
        cur=self.data
        for bit in key.split('.'):
            try: cur=cur[int(bit)] if isinstance(cur,list) else cur.get(bit)
            except (IndexError,AttributeError,TypeError): return None
        return cur
    def update_data(self,data):
        self.data=data; cpu=data.get('cpu',{}); mem=data.get('memory',{}); stor=(data.get('storage') or [{}])[0]; net=data.get('network',{}); device=data.get('device',{})
        usage=cpu.get('usage_percent') or 0; self.gauge.setValue(usage); self.cpu_hist.append(usage); self.spark.setValues(self.cpu_hist)
        self.device_label.setText((device.get('model') or 'LINUX DEVICE').upper()); self.soc_label.setText(f"{device.get('soc') or 'SOC N/A'} / {device.get('architecture') or 'ARCH N/A'}")
        self.cpu_model.setText(cpu.get('model') or 'CPU MODEL / N/A')
        current_freq=cpu.get('frequency_mhz'); max_freq=cpu.get('maximum_frequency_mhz')
        if current_freq is not None and max_freq is not None:
            freq_text=f'{current_freq:.0f} / {max_freq:.0f} MHz'
        elif current_freq is not None:
            freq_text=f'{current_freq:.0f} MHz / MAX N/A'
        else:
            freq_text='N/A'
        self.cpu_freq.setText(f'FREQUENCY  {freq_text}')
        self.temp.setText('THERMAL  '+(f"{cpu['temperature_c']:.1f} °C" if cpu.get('temperature_c') is not None else 'N/A'))
        if hasattr(self,'fan_temp_label'):
            temperature=cpu.get('temperature_c')
            self.fan_temp_label.setText(f'CPU TEMPERATURE  {temperature:.1f} °C' if temperature is not None else 'CPU TEMPERATURE  N/A')
            fan=data.get('fan') or {}
            if fan.get('available'):
                rpm=f"{fan['rpm']} RPM" if fan.get('rpm') is not None else 'RPM N/A'
                mode={1:'MANUAL',2:'AUTO',0:'OFF'}.get(fan.get('mode'),'MODE N/A')
                self.fan_label.setText(f"{fan.get('name') or 'FAN'}  {rpm}  /  {fan.get('percent')}% PWM  /  {mode}")
                controllable=bool(fan.get('controllable')) and not self.demo
                for button in self.fan_mode_buttons.values(): button.setEnabled(controllable)
                if not self.demo and not self._fan_initialised:
                    self._fan_original_mode=fan.get('mode'); self._fan_initialised=True
                    if fan.get('mode') == 2: self.fan_mode_buttons['SMART'].setChecked(True)
                current_mode={1:'MANUAL',2:'SMART AUTO',0:'OFF'}.get(fan.get('mode'),'MODE N/A')
                self.fan_status.setText(f'{current_mode}. SMART restores temperature control; ECO and TURBO use fixed PWM. Original mode is restored on exit.' if controllable else 'Fan detected; supported control is unavailable or permissions denied.')
            else:
                self.fan_label.setText('FAN  NOT DETECTED')
                for button in self.fan_mode_buttons.values(): button.setEnabled(False)
                self.fan_status.setText('CM5 cooling_fan interface not detected. I²C devices are not probed.')
        self.card_labels['memory'].setText(f"{mem.get('usage_percent',0):.0f}% USED\n{fmt_bytes(mem.get('used_bytes'))} / {fmt_bytes(mem.get('total_bytes'))}")
        self.card_labels['storage'].setText(f"{stor.get('usage_percent',0):.0f}% USED\n{fmt_bytes(stor.get('used_bytes'))} / {fmt_bytes(stor.get('total_bytes'))}")
        self.card_labels['gpu'].setText(f"{data.get('gpu',{}).get('model') or 'GPU N/A'}\nFREQUENCY N/A")
        self.card_labels['system'].setText(f"UPTIME {self._uptime(data.get('system',{}).get('uptime_seconds'))}\n{data.get('system',{}).get('os') or 'OS N/A'}")
        self._refresh_network_summary()
        self._populate_detail()
    def _populate_detail(self):
        for title,grid in self.page_labels:
            while grid.count():
                item=grid.takeAt(0); w=item.widget(); w and w.deleteLater()
            for i,(label,key) in enumerate(self._rows(title)):
                value=self._value(key)
                if key == 'network.ssid' and value and not self.ssid_visible: value='••••••••'
                if key == 'cpu.temperature_c' and isinstance(value,(int,float)): value=f'{value:.1f} °C'
                elif key.endswith('_bytes'): value=fmt_bytes(value)
                elif key.endswith('_mhz') and isinstance(value,(int,float)): value=f'{value:.1f} MHz'
                elif value is None: value='N/A'
                else: value=str(value)
                a=QLabel(label.upper()); a.setStyleSheet('color:#829489;font-weight:bold'); b=QLabel(value); b.setTextInteractionFlags(Qt.TextSelectableByMouse); b.setStyleSheet('font-family:monospace;color:#76FF85')
                grid.addWidget(a,i,0); grid.addWidget(b,i,1)
    def _demo_update(self):
        t=time.monotonic()-self.started; cpu=35+25*math.sin(t/5); temp=48+4*math.sin(t/9)
        self.update_data({'device':{'model':'Hackberry Pi','soc':'BCM2712 / Compute Module 5','architecture':'aarch64'},'cpu':{'model':'4× Cortex-A76','cores':4,'usage_percent':cpu,'frequency_mhz':1200+cpu*12,'maximum_frequency_mhz':2400,'temperature_c':temp},'memory':{'total_bytes':8*1024**3,'used_bytes':3.1*1024**3,'available_bytes':4.9*1024**3,'usage_percent':38},'storage':[{'mount':'/','total_bytes':64*1024**3,'used_bytes':21*1024**3,'available_bytes':43*1024**3,'usage_percent':33}], 'gpu':{'model':'VideoCore VII'},'system':{'os':'DEMO SYSTEM','hostname':'berrycore-demo','kernel':'N/A','architecture':'aarch64','uptime_seconds':4821},'network':{'interfaces':['wlan0'],'ssid':'DEMO-NET','download_bps':102400,'upload_bps':8192,'received_bytes':1024**3,'transmitted_bytes':120*1024**2,'ip_address':'192.0.2.1'},'battery':{'available':False}})
    @staticmethod
    def _uptime(s):
        if s is None:return 'N/A'
        return f'{int(s//3600)}h {int(s%3600//60)}m'
    def _tick_clock(self):
        now=time.strftime('%Y-%m-%d  %H:%M:%S %Z')
        self.clock.setText(now)
        if hasattr(self,'system_time_label'): self.system_time_label.setText('LOCAL TIME  '+now)
    def _set_ssid_visible(self,visible):
        self.ssid_visible=bool(visible)
        for button in self.ssid_buttons:
            button.blockSignals(True); button.setChecked(self.ssid_visible); button.setText('HIDE SSID' if self.ssid_visible else 'SHOW SSID'); button.blockSignals(False)
        self._refresh_network_summary(); self._populate_detail()
    def _refresh_network_summary(self):
        network=self.data.get('network',{})
        ssid=network.get('ssid')
        if ssid and not self.ssid_visible: ssid='••••••••'
        link=ssid or ', '.join(network.get('interfaces') or []) or 'NO LINK'
        self.network_summary.setText(f"{link}     ↓ {fmt_bytes(network.get('download_bps'))}/s     ↑ {fmt_bytes(network.get('upload_bps'))}/s")
    def _build_apps_screen(self):
        page=QWidget(); layout=QVBoxLayout(page); layout.setContentsMargins(0,0,0,0)
        panel=HudPanel('KALI / DEBIAN APPLICATIONS'); panel_layout=QVBoxLayout(panel); panel_layout.setContentsMargins(12,30,12,12); panel_layout.setSpacing(10)
        intro=QLabel('Install selected applications from your configured APT repositories. Admin approval may be requested by the system.'); intro.setWordWrap(True); panel_layout.addWidget(intro)
        app_card=HudPanel('TELEGRAM DESKTOP'); card_layout=QVBoxLayout(app_card); card_layout.setContentsMargins(12,30,12,12); card_layout.setSpacing(8)
        description=QLabel('Telegram Desktop · package: telegram-desktop'); description.setWordWrap(True); card_layout.addWidget(description)
        self.telegram_status=QLabel('Checking package status…'); card_layout.addWidget(self.telegram_status)
        self.telegram_button=QPushButton('CHECKING…'); self.telegram_button.setMinimumHeight(56); self.telegram_button.clicked.connect(self._telegram_action); card_layout.addWidget(self.telegram_button)
        panel_layout.addWidget(app_card); panel_layout.addStretch(1); layout.addWidget(panel); self.pages.addWidget(page)
        self._refresh_telegram_state()
    def _telegram_installed(self):
        return bool(shutil.which('telegram-desktop') or Path('/usr/bin/telegram-desktop').is_file())
    def _refresh_telegram_state(self):
        installed=self._telegram_installed()
        self.telegram_button.setText('LAUNCH TELEGRAM' if installed else 'INSTALL TELEGRAM')
        self.telegram_status.setText('Installed on this system.' if installed else 'Not installed · available from APT when enabled for this OS.')
    def _telegram_action(self):
        if self._telegram_installed():
            executable=shutil.which('telegram-desktop') or '/usr/bin/telegram-desktop'
            if executable: QProcess.startDetached(executable,[])
            else: self.telegram_status.setText('Telegram is installed but its launcher was not found.')
            return
        pkexec=shutil.which('pkexec'); apt_get=shutil.which('apt-get')
        if not pkexec or not apt_get:
            self.telegram_status.setText('This installer needs apt-get and pkexec. Use the graphical package manager for this distribution.')
            return
        answer=QMessageBox.question(self,'Install Telegram Desktop','Install telegram-desktop from the configured APT repositories? The system will request administrator approval.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
        if answer != QMessageBox.Yes: return
        self.telegram_button.setEnabled(False); self.telegram_status.setText('Refreshing APT package lists… system authorization may be requested.')
        self._apt_get=apt_get; self._pkexec=pkexec; self._apt_output=''
        self._start_apt_stage('update')
    def _start_apt_stage(self,stage):
        process=QProcess(self); process.setProcessChannelMode(QProcess.MergedChannels)
        process.readyReadStandardOutput.connect(lambda p=process:self._read_install_output(p))
        process.finished.connect(lambda code,status,s=stage:self._telegram_install_finished(s,code,status))
        process.errorOccurred.connect(lambda _error:self.telegram_status.setText('Could not start the APT package manager.'))
        self.app_install_process=process
        args=[self._apt_get,'update'] if stage == 'update' else [self._apt_get,'install','-y','--no-install-recommends','telegram-desktop']
        process.start(self._pkexec,args)
    def _read_install_output(self,process):
        output=bytes(process.readAllStandardOutput()).decode('utf-8','replace').strip()
        if output:
            self._apt_output=(self._apt_output+'\n'+output)[-2000:]
            self.telegram_status.setText(output[-220:])
    def _telegram_install_finished(self,stage,exit_code,_exit_status):
        if stage == 'update' and exit_code == 0:
            self.telegram_status.setText('Package lists refreshed. Installing Telegram Desktop…')
            self._apt_output=''
            self._start_apt_stage('install')
            return
        self.telegram_button.setEnabled(True); self._refresh_telegram_state()
        if stage == 'install' and exit_code == 0 and self._telegram_installed():
            self.telegram_status.setText('Telegram Desktop installed. Use LAUNCH TELEGRAM to open it.')
        else:
            detail=' '.join(self._apt_output.splitlines()[-3:])
            cause=detail[-380:] if detail else 'No package manager output was returned.'
            self.telegram_status.setText(f'APT {stage} failed (exit {exit_code}): {cause}')
    def _sync_clock(self):
        pkexec=shutil.which('pkexec'); timedatectl=shutil.which('timedatectl')
        if not pkexec or not timedatectl:
            self.time_sync_status.setText('Network time control is unavailable (pkexec or timedatectl is missing).')
            return
        answer=QMessageBox.question(self,'Synchronize system clock','Enable network time synchronization? The system may ask for administrator approval.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
        if answer != QMessageBox.Yes: return
        self.time_sync_button.setEnabled(False); self.time_sync_status.setText('Requesting network time synchronization…')
        self.time_sync_process=QProcess(self)
        self.time_sync_process.finished.connect(self._clock_sync_finished)
        self.time_sync_process.errorOccurred.connect(lambda _error:self._clock_sync_error())
        self.time_sync_process.start(pkexec,[timedatectl,'set-ntp','true'])
    def _clock_sync_finished(self,exit_code,_exit_status):
        self.time_sync_button.setEnabled(True)
        self.time_sync_status.setText('Network time synchronization enabled.' if exit_code == 0 else 'Could not enable network time sync. Check authorization and the system time service.')
    def _clock_sync_error(self):
        self.time_sync_button.setEnabled(True); self.time_sync_status.setText('Could not start the system time service.')
    def _set_autostart(self,enabled):
        config_home=Path(os.environ.get('XDG_CONFIG_HOME',Path.home()/'.config'))
        autostart_file=config_home/'autostart'/'berrycore.desktop'
        try:
            if enabled:
                autostart_file.parent.mkdir(parents=True,exist_ok=True)
                executable=shutil.which('berrycore') or str(Path(sys.argv[0]).resolve())
                executable=executable.replace('\\','\\\\').replace('"','\\"')
                autostart_file.write_text('[Desktop Entry]\nType=Application\nName=BerryCore\nComment=Hardware monitoring HUD\nExec="'+executable+'"\nTerminal=false\nX-GNOME-Autostart-enabled=true\n',encoding='utf-8')
            else:
                autostart_file.unlink(missing_ok=True)
            self.settings['auto_start']=bool(enabled); save_settings(self.settings)
        except OSError as exc:
            self.autostart_toggle.blockSignals(True); self.autostart_toggle.setChecked(not enabled); self.autostart_toggle.blockSignals(False)
            QMessageBox.warning(self,'Startup setting could not be saved',str(exc))
    def _apply_fan_mode(self,mode):
        if self.demo or not hasattr(self,'fan_mode_buttons') or not self.fan_mode_buttons[mode].isEnabled(): return
        ok,error=set_fan_mode(mode)
        self._fan_mode_changed = self._fan_mode_changed or ok
        if ok:
            self.fan_mode_buttons[mode].setChecked(True)
            self.fan_status.setText({'SMART':'SMART selected: system thermal control active.','ECO':'ECO selected: fixed 45% PWM.','TURBO':'TURBO selected: fixed 100% PWM.'}[mode])
        else:
            self.fan_status.setText(error)
    def _nav_state(self,i):
        for j,b in enumerate(self.nav_buttons): b.setStyleSheet('color:#76FF85;border-bottom:3px solid #76FF85' if i==j else '')
    def keyPressEvent(self,e):
        if Qt.Key_1<=e.key()<=Qt.Key_6:self.pages.setCurrentIndex(e.key()-Qt.Key_1)
        elif e.key()==Qt.Key_F11:self.showNormal() if self.isFullScreen() else self.showFullScreen()
        elif e.key()==Qt.Key_Escape and self.isFullScreen():self.showNormal()
        elif e.key()==Qt.Key_Q and e.modifiers() & Qt.ControlModifier:self.close()
        else:super().keyPressEvent(e)
    def closeEvent(self,e):
        if hasattr(self,'worker') and self.worker.isRunning():self.worker.stop()
        if self._fan_mode_changed: restore_fan_mode(self._fan_original_mode)
        super().closeEvent(e)
