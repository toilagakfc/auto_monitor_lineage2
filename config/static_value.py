class StaticValues:
    # ----------- Main Value -----------
    App_Version = "1"
    FileIni = 'config.ini'
    Game_Title = "Auto L2 Listener Tool"
    W = 720
    H = 500
    MAXROWS = 5
    RES_WIDTH = 500
    RES_HEIGHT = 500
    KEY_DIALOG = "ui/widgets/FrmKey.ui"
    MAIN_WINDOW = "ui/widgets/FrmMain.ui"
    MINI2SYSTRAY = 1
    # ----------- App Value -----------
    MODULE = "NWindow.DLL"
    BASE_OFFSET = 0x01386B80

    HP_OFFSETS = [
        0x20,
        0x630,
        0x1F8,
        0,
        0xC,
        0x90,
        0x220
    ]

    MAXHP_OFFSETS = [
        0x20,
        0x630,
        0x1F8,
        0,
        0xC,
        0x90,
        0x228
    ]
    
    delayStep_ms = 50
    # ----------- TELEGRAM Value -----------
    token = ""
    chat_id = ""

    
    
    
    