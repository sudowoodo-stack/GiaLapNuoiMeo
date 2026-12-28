using UnityEngine;

[CreateAssetMenu(menuName="Mực/Quy tắc sinh hoạt")]
public sealed class HomeRules : ScriptableObject
{
    [Min(0)] public int dailyBudget=100000;
    [Min(1)] public int kibblePrice=65000;
    [Min(1)] public int orangePrice=32000;
    [Min(1)] public int ballPrice=24000, matPrice=52000;
    [Min(1)] public float wakeSeconds=25;
    public int Price(int id)=>id switch{
        22=>kibblePrice,23=>orangePrice,26=>ballPrice,27=>matPrice,_=>0};
    public static string Money(int value) => value.ToString("N0",System.Globalization.CultureInfo.InvariantCulture).Replace(',', '.')+" đ";
}
