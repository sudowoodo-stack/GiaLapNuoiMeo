using UnityEngine;

[System.Serializable]
public sealed class Inventory
{
    public int spent, salmon;
    public bool ball, mat;
    public bool Valid(HomeRules rules)=>spent>=0&&spent<=rules.dailyBudget&&salmon>=0&&salmon<=12;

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
