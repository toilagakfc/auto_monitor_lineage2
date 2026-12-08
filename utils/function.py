from configparser import ConfigParser
import time
from config.static_value import StaticValues
import os
class Functions:

    def SetActiveThis():
        pass
            

    # // Token: 0x06000860 RID: 2144 RVA: 0x0000C270 File Offset: 0x0000A470
    def SetActiveWind(intp: int):
        try:
            time.sleep(StaticValues.DELAY_STEP)
            # if (intp != IntPtr.Zero)
                # Functions.SetForegroundWindow(intp);
                
        except:
            pass
                    
    def convertToInt(text: str, defaultValue: int) -> int:
        num = defaultValue;
        result = None
        try:
            num = int(text);
            result = num;
        
        except:
            result = num;
        
        return result;
    

    @staticmethod
    def CreateFileIni():
        if not os.path.exists(StaticValues.FileIni):
            config = ConfigParser()
            config["Main"] = {
                "MAXROWS": 5,
                "W": 720,
                "H": 500,
                "RES_WIDTH": StaticValues.RES_WIDTH,
                "RES_HEIGHT": StaticValues.RES_HEIGHT,
                "MINI2SYSTRAY": 1,
            }
            config["TELEGRAM"]={
                "token": "",
                "chatid": ""
            }
            with open(StaticValues.FileIni, "w", encoding="utf-8") as f:
                config.write(f)

        Functions.UpgradeVersion()
    
    def UpgradeVersion():
        if (StaticValues.App_Version == "20141221"):
            s = Functions.ReadNWriteIni("Main", "App_Version", "0")
            if (int(s) < int(StaticValues.App_Version)):
                config = ConfigParser()
                config.read(StaticValues.FileIni)
                config.set("Main", "App_Version", StaticValues.App_Version)
                config.set("Main", "Game_Title", StaticValues.Game_Title)
            with open(StaticValues.FileIni, "w", encoding="utf-8") as f:
                config.write(f)
            
        
    # // Token: 0x06000864 RID: 2148 RVA: 0x0000C448 File Offset: 0x0000A648
    def ReadNWriteIni(Section: str, key: str, defaultValue: str):
        result = None
        try:
            config = ConfigParser()
            config.read(StaticValues.FileIni)
            text = config.get(Section,key)
            if text == "":
                config.set(Section, key, defaultValue )
                result = defaultValue
            else:
                result = text
        except:
            result = defaultValue
        
        return result
                    
    
    # // Token: 0x06000867 RID: 2151 RVA: 0x0000C51C File Offset: 0x0000A71C
    def AddLogFile( func: str, descr: str):
        if StaticValues.iLog != 0:
            try:

                pass
            except:
                pass
                            
        
    


