Unicode true
SetCompressor /SOLID lzma
!include "MUI2.nsh"
!include "LogicLib.nsh"

!define AD "Apotheon Türkçe Yama"
!define SURUM "1.1"
!define KALDIR_ANAHTAR "Software\Microsoft\Windows\CurrentVersion\Uninstall\ApotheonTR"

Name "${AD}"
OutFile "ApotheonTR-Kurulum.exe"
RequestExecutionLevel admin
InstallDir "$PROGRAMFILES32\Steam\steamapps\common\Apotheon"
BrandingText "${AD} ${SURUM}"
ShowInstDetails show
ShowUninstDetails show

VIProductVersion "1.1.0.0"
VIAddVersionKey /LANG=1055 "ProductName" "${AD}"
VIAddVersionKey /LANG=1055 "FileDescription" "Apotheon için gayriresmi Türkçe çeviri yaması"
VIAddVersionKey /LANG=1055 "FileVersion" "${SURUM}"
VIAddVersionKey /LANG=1055 "LegalCopyright" "Apotheon © Alientrap. Gayriresmi hayran çevirisi."

!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE "Apotheon Türkçe Yama"
!define MUI_WELCOMEPAGE_TEXT "Bu sihirbaz Apotheon'a Türkçe çeviriyi kuracak. Kurulum oyun dosyası içermez; bilgisayarınızdaki orijinal dosyaları doğrular ve çeviriyi onların üzerine uygular:$\r$\n$\r$\n• Diyaloglar, eşyalar, görevler, harita ve ipuçları$\r$\n• Menüler ve açılış videosu altyazıları$\r$\n• Türkçe harfli fontlar$\r$\n$\r$\nDeğişen her dosyanın orijinali .orig olarak yedeklenir; yamayı Denetim Masası'ndan ya da oyun klasöründeki ApotheonTR-Kaldir.exe ile kaldırabilirsiniz.$\r$\n$\r$\nDevam etmeden önce oyunu kapatın."
!define MUI_DIRECTORYPAGE_TEXT_TOP "Apotheon'un kurulu olduğu klasörü seçin (içinde Apotheon.exe bulunmalı). Steam'de: Kitaplık → Apotheon → sağ tık → Yönet → Yerel dosyalara göz at."
!define MUI_FINISHPAGE_TITLE "Kurulum tamamlandı"
!define MUI_FINISHPAGE_TEXT "Türkçe yama kuruldu. Steam'in dosya bütünlüğü doğrulaması ya da bir oyun güncellemesi yamayı geri alabilir; o durumda kurulumu yeniden çalıştırmanız yeterli."

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Turkish"


; Bir dosyayi kaldirir: .orig varsa geri yukler, yoksa (yamayla gelen yeni dosya) siler.
!macro TRUNFILE REL
  ${If} ${FileExists} "$INSTDIR\${REL}.orig"
    Delete "$INSTDIR\${REL}"
    Rename "$INSTDIR\${REL}.orig" "$INSTDIR\${REL}"
  ${Else}
    Delete "$INSTDIR\${REL}"
  ${EndIf}
!macroend

Function .onInit
  ; Steam klasorunu kayit defterinden bulmayi dene
  ReadRegStr $0 HKCU "Software\Valve\Steam" "SteamPath"
  ${If} $0 != ""
    ${If} ${FileExists} "$0\steamapps\common\Apotheon\Apotheon.exe"
      StrCpy $INSTDIR "$0\steamapps\common\Apotheon"
    ${EndIf}
  ${EndIf}
FunctionEnd

Function .onVerifyInstDir
  IfFileExists "$INSTDIR\Apotheon.exe" +2 0
    Abort
FunctionEnd

Section "Türkçe yama" SecAna
  SectionIn RO
  ; Oyun acik mi? Apotheon.exe kilitliyse yeniden adlandirma basarisiz olur.
  ClearErrors
  FileOpen $1 "$INSTDIR\Apotheon.exe" a
  ${If} ${Errors}
    MessageBox MB_ICONSTOP "Apotheon.exe kullanımda görünüyor. Lütfen oyunu (ve gerekiyorsa Steam'i) kapatıp kurulumu yeniden başlatın."
    Abort
  ${EndIf}
  FileClose $1

  DetailPrint "Yama dosyaları hazırlanıyor..."
  InitPluginsDir
  SetOutPath "$PLUGINSDIR\arac"
  File "arac\*.*"
  SetOutPath "$PLUGINSDIR\yama"
  File /r "yama\*.*"
  DetailPrint "Oyun dosyaları doğrulanıyor ve yamalanıyor..."
  nsExec::ExecToLog '"$PLUGINSDIR\arac\ApotheonTR-Yama.exe" "$INSTDIR" "$PLUGINSDIR\yama"'
  Pop $0
  ${If} $0 != "0"
    SetOutPath "$TEMP"
    MessageBox MB_ICONSTOP "Yama uygulanamadı (kod $0). Ayrıntılar listede.$\r$\n$\r$\nOyun dosyalarında hiçbir değişiklik yapılmadı. Oyunu kapatıp tekrar deneyin; sorun sürerse Steam'de: Apotheon → Özellikler → Yüklü Dosyalar → Oyun dosyalarının bütünlüğünü doğrula."
    Abort
  ${EndIf}
  SetOutPath "$INSTDIR"
  File "yama\ApotheonTR.dll"
  File "/oname=ApotheonTR-Lisanslar.txt" "arac\UCUNCU-TARAF.txt"
  SetOutPath "$INSTDIR"
  WriteUninstaller "$INSTDIR\ApotheonTR-Kaldir.exe"
  WriteRegStr HKLM "${KALDIR_ANAHTAR}" "DisplayName" "${AD}"
  WriteRegStr HKLM "${KALDIR_ANAHTAR}" "DisplayVersion" "${SURUM}"
  WriteRegStr HKLM "${KALDIR_ANAHTAR}" "Publisher" "Hayran çevirisi"
  WriteRegStr HKLM "${KALDIR_ANAHTAR}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKLM "${KALDIR_ANAHTAR}" "UninstallString" '"$INSTDIR\ApotheonTR-Kaldir.exe"'
  WriteRegDWORD HKLM "${KALDIR_ANAHTAR}" "NoModify" 1
  WriteRegDWORD HKLM "${KALDIR_ANAHTAR}" "NoRepair" 1

SectionEnd

Section "Uninstall"
  ClearErrors
  FileOpen $1 "$INSTDIR\Apotheon.exe" a
  ${If} ${Errors}
    MessageBox MB_ICONSTOP "Apotheon.exe kullanımda görünüyor. Lütfen oyunu kapatıp yeniden deneyin."
    Abort
  ${EndIf}
  FileClose $1
  DetailPrint "Orijinal dosyalar geri yükleniyor..."
  !include "dosyalar_kaldir.nsh"
  Delete "$INSTDIR\ApotheonTR-Kaldir.exe"
  Delete "$INSTDIR\ApotheonTR.dll"
  Delete "$INSTDIR\ApotheonTR-Lisanslar.txt"
  DeleteRegKey HKLM "${KALDIR_ANAHTAR}"
SectionEnd
