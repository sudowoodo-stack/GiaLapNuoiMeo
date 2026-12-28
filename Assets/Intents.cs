using UnityEngine;

public partial class Home
{
    const int LetChoose=28, Discover=29, TakeBreak=30;
    DayRhythm rhythm=new();
    Intent? chosen;
    float sleepUntil;

    Intent suggested=>chosen??(needs.hunger>=74&&!rhythm.bowl?Intent.Eat:
        morning&&!AwakeCat?rhythm.morningWish:needs.energy<20?Intent.Rest:
        needs.mood<52?Intent.Play:Intent.Comfort);

    static Intent? Purpose(int id,bool awake)=>id switch{
        0 when !awake=>Intent.Rest,
        0 or 11 or 17=>Intent.Comfort,
        18 or Toss=>Intent.Play,
        Discover=>Intent.Explore,
        1=>Intent.Eat,
        TakeBreak=>Intent.Rest,
        LetChoose=>Intent.Free,
        _=>null
    };

    string BlockReason(int id){
        if(Purpose(id,AwakeCat) is not Intent intent)return null;
        if(intent==Intent.Eat&&rhythm.bowl)return "Trong bát vẫn còn một phần hạt.";
        if(rhythm.Left(intent)==0)return "Hôm nay thế là đủ rồi. Thử một ý định khác nhé.";
        if(intent==Intent.Play&&(!AwakeCat||needs.energy<12||needs.hunger>=74))
            return "Để Mực ăn no và nghỉ ngơi trước nhé.";
        if(id==Discover&&!AwakeCat)return "Mực đang ngủ. Nhấn F để gọi trước khi khám phá.";
        if(id is Discover or LetChoose or TakeBreak && Roaming && visit is 1 or 2)
            return "Chờ Mực dùng bữa xong nhé.";
        return null;
    }

    void SelectIntent(Intent intent){
        OpenBag(false);
        hide=false;
        if(outside){Say("Về tầng 5 để ở bên Mực nhé.");return;}
        if(active>=0||performing||pending||jumping||hunting){Say("Chờ Mực một chút nhé.");return;}
        int id=intent switch{
            Intent.Free=>LetChoose,Intent.Rest=>TakeBreak,Intent.Explore=>Discover,
            Intent.Play=>18,Intent.Eat=>1,_=>11
        };
        string reason=BlockReason(id);
        if(reason!=null){Say(reason,5);return;}
        chosen=intent;
        if(id is LetChoose or TakeBreak or Discover)RequestAction(id);
        else Say(GoalHint(NextGoal()),5);
    }

    bool ConfirmSleep(){
        if(Time.unscaledTime<sleepUntil){sleepUntil=0;return true;}
        hide=false;
        sleepUntil=Time.unscaledTime+5;
        string warning=!rhythm.bowl&&needs.hunger+(morning?37:18)>=74?"Mực sẽ đói khi thức dậy.":
            morning?"Bạn sẽ bỏ qua ca làm.":!rhythm.water?"Mực sẽ hồi ít sức hơn.":"Mai thức dậy lúc 07:00.";
        Say((outside?"Về nhà ngủ? ":"Ngủ luôn? ")+warning+" Nhấn R lần nữa để xác nhận.",5);
        return false;
    }

    // Choices without a hand animation are resolved once, by the host.
    void LeadCat(int id){
        var intent=Purpose(id,AwakeCat).Value;
        if(!rhythm.TrySpend(intent))return;
        chosen=null;
        Refresh();
        if(id==LetChoose){
            if(AwakeCat){
                if(rhythm.bowl)CatTrip(1,new(-1.45f,FloorY,targets[1].z));
                else Decide();
            }
            if(state!=CatState.AskFood)Say("Mực tự chọn   ·   "+MoodLabel());
        }else if(id==Discover){
            bool windowOpen=!closed[0]||!closed[1];
            bool fish=!windowOpen||rhythm.uses[(int)intent]%2==1;
            needs.energy=Mathf.Max(0,needs.energy-5);
            needs.mood=Mathf.Min(100,needs.mood+6);
            CatTrip(fish?8:0,fish?new Vector3(-1.1f,FloorY,-.22f):spots[1]);
            Say(fish?"Cùng Mực ngắm cá bên giường.":"Mực muốn ngó ra ngoài cửa sổ.");
        }else{
            needs.energy=Mathf.Min(100,needs.energy+24);
            if(Roaming){walker.gameObject.SetActive(false);cat.gameObject.SetActive(true);visit=0;}
            state=CatState.Sleep;restTime=18;
            if(!AwakeCat)wakeClock=0;
            Say("Hai bạn nghỉ 25 phút. Mực đã hồi sức.");
        }
        SaveDay();
    }

    string MorningNote()=>rhythm.morningWish switch{
        Intent.Eat=>"Mực sẽ tìm đến bát hạt khi thức dậy.",
        Intent.Comfort=>"Sáng nay Mực muốn quấn quýt bên bạn.",
        Intent.Play=>"Mực dậy với đôi chân háo hức muốn chơi.",
        Intent.Explore=>"Sáng nay Mực muốn ra ngắm cá.",
        Intent.Rest=>"Mực muốn ngủ nướng thêm một lát.",
        _=>"Mực đang nghỉ trên chăn. Cứ để cậu ấy tự thức."
    };

    int NextGoal(){
        if(outside){
            if(needs.hunger>=74&&!rhythm.bowl)return 21;
            return StreetAvailable(22)?22:!Has(13)?24:HasOrange?25:21;
        }
        if(chosen==null&&morning&&needs.hunger<74)return 6;
        return suggested switch{
            Intent.Eat=>rhythm.bowl?0:1,
            Intent.Rest=>5,
            Intent.Free=>LetChoose,
            Intent.Explore=>8,
            _=>0
        };
    }

    string Next()=>NextGoal() switch{
        0 when suggested==Intent.Eat=>"Một phần hạt đang chờ Mực",
        0 when suggested==Intent.Play=>"Chơi · T ném bóng hoặc G thả mồi",
        0 when !AwakeCat=>"Mực đang ngủ · F để gọi",
        0=>focus==0?"An ủi · E vuốt ve hoặc B lau lông":"An ủi · F gọi Mực lại gần",
        1=>needs.hunger>=74?"Mực đói · Bát hạt cạnh tường":"Ăn · Nhìn vào bát hạt",
        5=>"Nghỉ cùng Mực · Tab hoặc R để ngủ",
        6=>"Đi làm hoặc ở nhà tùy bạn",
        8=>"Khám phá · Đến bên bể cá",
        LetChoose=>"V · Để Mực tự quyết",
        22=>"Tiệm Mực · Hạt cá hồi",24=>"Cho cá koi ăn",25=>"Ăn cam ở ghế gỗ",_=>"Sảnh An Bình · Lên tầng 5"
    };

    string GoalHint(int id)=>id switch{
        0 when suggested==Intent.Eat=>"Bát đã có hạt. Hãy lùi lại, để Mực tự đến ăn.",
        0 when suggested==Intent.Play=>"Nhìn vào Mực khi ngồi yên và nhấn T. Hoặc ngắm sàn rồi nhấn G.",
        0=>"Gọi Mực bằng F. Khi cậu ấy ngồi, nhìn xuống và nhấn E để vuốt, B để lau lông.",
        1=>"Nhìn bát cạnh túi hạt, nhấn E để đổ một phần. Hạt thường miễn phí.",
        5=>"Mở Tab để nghỉ 25 phút. Muốn sang ngày mới, nhấn R rồi xác nhận.",
        6=>"E ở cửa để đi làm hoặc ở bàn để làm tại nhà. Cà phê, cá và cây đều tùy chọn.",
        8=>"Mực có thể cùng bạn ngắm cá. Cho cá ăn là tùy chọn.",
        22 or 24 or 25=>"Tự do đi dạo. Nhìn cửa sảnh An Bình rồi nhấn E để về nhà.",
        21=>"Nhấn E ở sảnh để về tầng 5. Mực đang ở trong phòng.",
        _=>"Quan sát xem Mực chọn đi đâu. Bạn có thể đổi ý định trong Tab."
    };
}
