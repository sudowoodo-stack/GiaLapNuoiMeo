using UnityEngine;

public partial class Home
{
    const string MotionPref="muc.accessibility.reduced_motion", ContrastPref="muc.accessibility.high_contrast", CarePref="muc.careKey";
    bool catReducedMotion,catHighContrast;
    static readonly KeyCode[] careKeys={KeyCode.Space,KeyCode.Return,KeyCode.LeftControl};
    int careIndex;

    void InitCatUX(){
        if(checking)return;
        catReducedMotion=PlayerPrefs.GetInt(MotionPref)==1;
        catHighContrast=PlayerPrefs.GetInt(ContrastPref)==1;
        careIndex=Mathf.Clamp(PlayerPrefs.GetInt(CarePref),0,careKeys.Length-1);
    }
    void CatUXTick(){
        if(checking||paused||reading||observing)return;
        if(Input.GetKeyDown(KeyCode.F7)){
            catReducedMotion=!catReducedMotion;
            PlayerPrefs.SetInt(MotionPref,catReducedMotion?1:0);
            Say(catReducedMotion?"Đã giảm chuyển động của Mực.":"Đã khôi phục chuyển động của Mực.",2);
        }else if(Input.GetKeyDown(KeyCode.F8)){
            catHighContrast=!catHighContrast;
            PlayerPrefs.SetInt(ContrastPref,catHighContrast?1:0);
            Say(catHighContrast?"Nhịp chăm sóc · Tương phản cao":"Nhịp chăm sóc · Mặc định",2);
        }else if(Input.GetKeyDown(KeyCode.F9)){
            careIndex=(careIndex+1)%careKeys.Length;
            PlayerPrefs.SetInt(CarePref,careIndex);
            Say("Phím chăm sóc · "+careKeys[careIndex],2);
        }else return;
        PlayerPrefs.Save();
    }
    float CatMotion(float value)=>catReducedMotion?value*.35f:value;
    Color CatCueColor=>catHighContrast?new Color(1,.92f,.18f):Mint;
    int CatCueTextSize=>catHighContrast?20:17;
}
