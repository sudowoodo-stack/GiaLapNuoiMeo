using UnityEngine;

[System.Serializable]
public sealed class Inventory
{
    public int spent, salmon;
    public bool ball, mat;
    public int stamps, errands, catches;
    public bool Valid(HomeRules rules)=>spent>=0&&spent<=rules.dailyBudget&&salmon>=0&&salmon<=12&&
        stamps>=0&&stamps<1000000&&errands is >=0 and <=3&&catches is >=0 and <3;

    // Bit 0 and bit 1 record the two optional activities in any order.
    static (int first,int second) Pair(int day)=>((day-1)%3) switch{
        0=>(8,11),1=>(17,18),_=>(0,19)};
    static string Activity(int id)=>id switch{
        8=>"Cho cá ăn",11=>"Chạm chân",17=>"Lau lông",18=>"Chơi bóng",0=>"Vuốt Mực",_=>"Bắt 3 lần"};
    public string Plan(int day){
        var (a,b)=Pair(day);
        if(errands==3)return "Đã hoàn thành   ·   +2 thân thiết";
        string first=(errands&1)==0?Activity(a):"Xong";
        string second=(errands&2)==0?Activity(b):"Xong";
        return first+"    /    "+second;
    }
    public bool Complete(int day,int id,CatNeeds needs){
        if(id==5){errands=0;return false;}
        if(errands==3)return false;
        var (a,b)=Pair(day);
        errands|=id==a?1:id==b?2:0;
        if(errands!=3)return false;
        stamps++;
        needs.bond=Mathf.Min(100,needs.bond+2);
        return true;
    }

    public bool CanBuy(HomeRules rules,int id)
    {
        int price=rules.Price(id);
        return price>0 && price<=rules.dailyBudget-spent &&
            (id!=26||!ball) && (id!=27||!mat) && (id!=22||salmon<=9);
    }
    public bool Buy(HomeRules rules,int id)
    {
        if(!CanBuy(rules,id))return false;
        spent+=rules.Price(id);
        if(id==26)ball=true;
        if(id==27)mat=true;
        if(id==22)salmon+=3;
        return true;
    }
    public void Reward(CatNeeds needs,int id)
    {
        if(id==1&&salmon>0){
            salmon--;
            needs.hunger=Mathf.Max(0,needs.hunger-20);
            needs.mood=Mathf.Min(100,needs.mood+9);
        }
        if(id==18&&ball)needs.mood=Mathf.Min(100,needs.mood+10);
        if(id==5)spent=0;
    }
}
