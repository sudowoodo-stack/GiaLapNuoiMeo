using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using System.Linq;
using System.Collections.Generic;
using System.IO;

public class SurfaceImport : AssetPostprocessor
{
    void OnPreprocessTexture()
    {
        if(!assetPath.StartsWith("Assets/Surface/")) return;
        var t=(TextureImporter)assetImporter;
        if(assetPath.EndsWith("Courtyard.hdr")){t.textureShape=TextureImporterShape.TextureCube;t.generateCubemap=TextureImporterGenerateCubemap.Cylindrical;t.sRGBTexture=false;return;}
        if(assetPath.EndsWith("ing.png")||assetPath.EndsWith("Night.png")){
            t.wrapMode=TextureWrapMode.Clamp;t.maxTextureSize=4096;
        }
        if(assetPath.Contains("nor_gl")) t.textureType=TextureImporterType.NormalMap;
        if(assetPath.Contains("_mask")) t.sRGBTexture=false;
        t.anisoLevel=8;
    }
}
public static class Apartment
{
    const string scene="Assets/Home.unity";
    const string mats="Assets/Finish/";
    static Dictionary<string,Material> cache=new();

    static void Refine(Material m)
    {
        if(m.shader.name!="HDRP/Lit")return;
        var n=m.name;
        // FBX materials use both named surfaces and palette IDs from the Art scripts.
        string[] parts=n.Split('_');
        string surface=parts.Length>1?parts[1]:n;
        string key=parts.Last().Split('.')[0];
        var mask=m.GetTexture("_MaskMap");
        if(mask){
            // HDRP reads smoothness from mask alpha. Keep the variation in the scan.
            (float low,float high,float normal)=mask.name switch{
                var t when t.StartsWith("rough_linen")=>(.035f,.24f,.52f),
                var t when t.StartsWith("pavement_02")=>(.08f,.37f,.58f),
                var t when t.Contains("plaster")=>(.055f,.29f,.28f),
                var t when t.StartsWith("weathered_brown_planks")=>(.10f,.42f,.46f),
                _=>(.18f,.57f,.32f) // sealed oak veneer
            };
            m.SetFloat("_SmoothnessRemapMin",low);
            m.SetFloat("_SmoothnessRemapMax",high);
            m.SetFloat("_Smoothness",(low+high)*.5f);
            m.SetFloat("_Metallic",0);
            if(m.GetTexture("_NormalMap"))m.SetFloat("_NormalScale",normal);
            return;
        }
        (float smooth,float metal)=surface switch{
            "Brass" or "Copper" or "CB924C" or "RingsLeft" or "RingsRight" or "DFB978"=>(.64f,.91f),
            "Steel" or "Inox" or "948980" or "B7B9BA" or "89918B"=>(.56f,.88f),
            "Alloy" or "424850" or "283538" or "364442"=>(.42f,.73f),
            "Satin" when parts[0]=="PC"=>(.51f,.81f),
            "Rubber"=>(.18f,0f),
            "Board"=>(.41f,0f),
            "Rotor" or "Obsidian" or "Graphite" or "171A1F"=>(.32f,0f),
            "Glass" or "Edge" or "Dial"=>(.95f,0f),
            "Water" or "Spring" or "Pour" or "Meniscus" or "532918"=>(.94f,0f),
            "Jade" or "Porcelain" or "F3E4C7" or "CBD9CA" or "C7D2C6" or "D4DBCE"=>(.72f,0f),
            "Enamel" or "SeaGlass" or "Indigo"=>(.57f,0f),
            "Bamboo" or "Beech" or "Walnut" or "Oak" or "AB693F" or "A36842" or "C6925D" or "74482F"=>(.36f,0f),
            "Bogwood" or "AD6332" or "B86E37" or "AE6939"=>(.23f,0f),
            "Stone" or "B7B5A5"=>(.43f,0f),
            "Slate0" or "Slate1" or "Slate2" or "938B7E" or "B1AB9D" or "999180" or "ADA392" or "7A766D" or "91867B"=>(.19f,0f),
            "Chambray" or "Cuff" or "Thread" or "Linen" or "DBC8AB" or "AnShirt" or "LinhShirt"
                or "AnTrim" or "LinhTrim" or "AnTrousers" or "LinhTrousers"=>(.13f,0f),
            "Leather"=>(.38f,0f),
            "Skin" or "AnSkin" or "LinhSkin" or "AnLid" or "LinhLid" or "Ear"=>(.34f,0f),
            "Nail" or "AnLip" or "LinhLip" or "Nose"=>(.51f,0f),
            "Hair" or "Whisker" or "Slate" or "Smoke"=>(.19f,0f),
            "Onyx" or "Sable" or "Milk" or "Kohl"=>(.12f,0f),
            "Pupil" or "Iris" or "Catchlight"=>(.77f,0f),
            "Amber" or "Honey" or "Bronze"=>(.59f,0f),
            "633923" or "803D22" or "A65B30"=>(.09f,0f),
            "A6B842" or "C23827" or "F48121" or "6B983B"=>(.40f,0f),
            "Fin" or "Coral" or "Neon" or "Pearl" or "Silver" or "D94821" or "ED6020" or "E99316" or "F1AE2B"=>(.58f,0f),
            _ when n.StartsWith("Dinner_")=>key is "32635D" or "FFF4D9" or "234D61"?(.68f,0f):(.35f,0f),
            _ when n.StartsWith("Sand")||surface.StartsWith("Sand")||n.StartsWith("Clump_")||n.StartsWith("Biscuit")||n.StartsWith("Pellet")=>(.08f,0f),
            _ when n.StartsWith("PC_")||surface.Contains("Glow")=>(.46f,0f),
            _ when surface.StartsWith("Leaf")=>(.31f,0f),
            _=>(.30f,0f)
        };
        m.SetFloat("_Smoothness",smooth);
        m.SetFloat("_Metallic",metal);
    }

    public static void RefineAll()
    {
        int count=0;
        foreach(string path in Directory.GetFiles(mats,"*.mat",SearchOption.AllDirectories)){
            var m=AssetDatabase.LoadAssetAtPath<Material>(path.Replace('\\','/'));
            if(!m||m.shader.name!="HDRP/Lit")continue;
            Refine(m);
            HDMaterial.ValidateMaterial(m);
            EditorUtility.SetDirty(m);
            count++;
        }
        AssetDatabase.SaveAssets();
        Debug.Log($"MUC refined {count} HDRP/Lit materials");
    }

    static Material Finish(Material src)
    {
        string n=src.name;
        if(cache.TryGetValue(n,out var old))return old;
        var m=AssetDatabase.LoadAssetAtPath<Material>(mats+n+".mat");
        if(!m){m=new Material(Shader.Find("HDRP/Lit")){name=n};AssetDatabase.CreateAsset(m,mats+n+".mat");}
        Color c=src.HasProperty("_BaseColor")?src.GetColor("_BaseColor"):src.color;
        string key=n.Split('_').Last();
        if(key.Length==6&&ColorUtility.TryParseHtmlString("#"+key,out Color swatch))c=swatch;
        if(key is "Onyx" or "Slate" or "Smoke" or "Sable" or "Milk") {
            if(key!="Milk")c*=1.45f;
            c.a=1;
            m.SetFloat("_DoubleSidedEnable",1);
        }
        if(key=="Spring")c=new Color(.34f,.54f,.52f);
        string tex=key switch {
            "C08F64" or "CD9E73" or "C79669" or "D2A57C" or "C49267"=>"white_oak_veneer",
            "AF784C" or "DBB181" or "70472F"=>"oak_veneer_01",
            "F2EADC" or "F8F1E4"=>"white_plaster_02",
            "D8B990" or "E4C7A4" or "CA855D" or "EAD9BB" or "FBF0DD" or "92A784" or "607D66"=>"rough_linen",_=>null};
        if(n.StartsWith("Street_Paving"))tex="pavement_02";
        if(n.StartsWith("Street_Wall"))tex="painted_plaster_wall";
        if(n.StartsWith("Street_Wood"))tex="weathered_brown_planks";
        if(tex!=null)
        {
            Texture2D Map(string suffix)=>AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Surface/"+tex+"_"+suffix);
            m.SetTexture("_BaseColorMap",Map("Diffuse.jpg"));
            m.SetTexture("_NormalMap",Map("nor_gl.jpg"));
            m.SetTexture("_MaskMap",Map("mask.png"));
            m.SetTextureScale("_BaseColorMap",Vector2.one*(tex=="rough_linen"?1.7f:.8f));
            if(n.StartsWith("Street_"))m.SetTextureScale("_BaseColorMap",Vector2.one*(tex=="pavement_02"?.29f:.43f));
            if(key=="D8B990"){
                m.SetTexture("_BaseColorMap",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Surface/Rug.jpg"));
                m.SetTextureScale("_BaseColorMap",Vector2.one/2.56f);
                m.SetTextureOffset("_BaseColorMap",Vector2.one*.5f);
            }
            c*=tex=="rough_linen"?1.65f:1.31f;c.a=1;
        }
        if(n.StartsWith("Hand_") && key is "Skin" or "Nail" or "Chambray" or "Cuff"){
            var atlas=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Models/Skin.png");
            if(atlas){c=Color.white;m.SetTexture("_BaseColorMap",atlas);}
        }
        if(n.Contains("Glow") || key=="Catchlight") m.SetColor("_EmissiveColor",c.linear*(key=="Catchlight"?2:17));
        if(n.Contains("_Glass_")||n.Contains("_Water_")){
            HDMaterial.SetSurfaceType(m,true);
            c.a=n.Contains("_Water_")?.23f:.065f;
            if(n.StartsWith("Park_Water_"))c.a=.36f;
            m.SetFloat("_EnableBlendModePreserveSpecularLighting",0);
        }
        if(n.StartsWith("PC_Glow"))m.SetColor("_EmissiveColor",c.linear*6.2f);
        if(n.StartsWith("Lift_Glow"))m.SetColor("_EmissiveColor",c.linear*5.6f);
        if(n.Contains("_Glint_")||n.Contains("_Meniscus_"))m.SetColor("_EmissiveColor",c.linear*1.7f);
        m.SetColor("_BaseColor",c);
        Refine(m);
        HDMaterial.ValidateMaterial(m);
        EditorUtility.SetDirty(m);
        if(!n.StartsWith("Room")) Debug.Log("SURFACE "+n+" "+c+" "+src.shader.name);
        return cache[n]=m;
    }
    static GameObject Model(string n)
    {
        var obj=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Models/"+n+".fbx"));
        obj.name=n;
        foreach(var r in obj.GetComponentsInChildren<Renderer>())
            r.sharedMaterials=r.sharedMaterials.Select(Finish).ToArray();
        return obj;
    }
    [MenuItem("Muc/Rebuild Home")]
    public static void Create()
    {
        Directory.CreateDirectory(mats); AssetDatabase.Refresh();cache.Clear();
        var s=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        foreach(var path in Directory.GetFiles("Assets/Settings","HDR*.asset",SearchOption.AllDirectories)){
            var a=AssetDatabase.LoadAssetAtPath<HDRenderPipelineAsset>(path);
            if(!a) continue;
            var settings=a.currentPlatformRenderPipelineSettings;
            settings.supportSSR=true;settings.supportSSGI=true;
            var dr=settings.dynamicResolutionSettings;
            dr.enabled=true;dr.advancedUpscalerNames=new List<string>{"DLSS"};dr.DLSSPerfQualitySetting=2;
            dr.DLSSUseOptimalSettings=true;dr.minPercentage=50;dr.maxPercentage=100;
            settings.dynamicResolutionSettings=dr;a.currentPlatformRenderPipelineSettings=settings;EditorUtility.SetDirty(a);
        }
        var pc=Model("PC");var tank=Model("Tank");var room=Model("Room");var care=Model("Care");var cat=Model("Cat");var hand=Model("Hand");
        var feeding=Model("Feeding");var grip=Model("HandGrip");var jug=Model("HandJug");
        var typing=Model("Typing");var left=Model("TypingLeft");
        var head=cat.GetComponentsInChildren<Transform>().First(t=>t.name=="Head");
        if(head.position.z>0)foreach(var obj in new[]{pc,tank,room,care,cat,hand,grip,jug,feeding,typing,left})
            obj.transform.Rotate(Vector3.up,180,Space.World);
        foreach(var obj in new[]{grip,jug,typing,left})obj.SetActive(false);
        left.transform.localScale=Vector3.Scale(left.transform.localScale,new Vector3(-1,1,1));
        cat.transform.position=Vector3.up*.014f;
        var eye=new GameObject("An",typeof(Camera),typeof(AudioListener),typeof(HDAdditionalCameraData));
        eye.tag="MainCamera";var cam=eye.GetComponent<Camera>();
        cam.fieldOfView=64;cam.nearClipPlane=.025f;cam.farClipPlane=110;
        eye.transform.position=new Vector3(0,1.54f,-1.96f);eye.transform.rotation=Quaternion.Euler(21,0,0);
        var hd=eye.GetComponent<HDAdditionalCameraData>();
        hd.antialiasing=HDAdditionalCameraData.AntialiasingMode.TemporalAntialiasing;
        hd.clearColorMode=HDAdditionalCameraData.ClearColorMode.Color;hd.backgroundColorHDR=new Color(.75f,1.2f,2.3f);
        hd.allowDynamicResolution=true;hd.allowDeepLearningSuperSampling=true;
        var game=eye.AddComponent<Home>();
        eye.AddComponent<PerfAudit>();
        game.rules=AssetDatabase.LoadAssetAtPath<HomeRules>("Assets/HomeRules.asset");
        game.lift=Model("Lift").transform;
        game.lift.SetPositionAndRotation(new Vector3(80,0,0),Quaternion.Euler(0,180,0));
        game.anAvatar=Model("An").transform;
        game.linhAvatar=Model("Linh").transform;
        game.anAvatar.gameObject.SetActive(false);
        game.linhAvatar.gameObject.SetActive(false);
        game.linhJournal=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Models/LinhJournal.png");
        game.faces=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Models/Faces.png");
        if(!game.linhJournal)throw new System.Exception("Missing Linh journal");
        game.room=room.transform;
        game.walker=Model("Walk").transform;
        game.walker.rotation=cat.transform.rotation;
        game.walker.gameObject.SetActive(false);
        game.street=new GameObject("Courtyard");
        var shop=Model("Shop");var park=Model("Park");
        foreach(var block in new[]{Model("Street"),shop,park}){
            block.transform.SetParent(game.street.transform,false);
            block.transform.rotation=Quaternion.Euler(0,180,0);
        }
        game.street.transform.position=new Vector3(160,0,0);
        game.bag=shop.transform.Find("TakeBag");game.orange=shop.transform.Find("TakeOrange");
        game.slice=Model("Slices").transform;
        game.slice.rotation=shop.transform.rotation;game.slice.gameObject.SetActive(false);
        game.koi=park.GetComponentsInChildren<Transform>().Where(t=>t.name.StartsWith("Koi")).ToArray();
        game.street.SetActive(false);
        var shade=GameObject.CreatePrimitive(PrimitiveType.Quad);
        shade.name="Mực • Contact";
        Object.DestroyImmediate(shade.GetComponent<Collider>());
        var contactMat=new Material(Shader.Find("HDRP/Unlit"));
        HDMaterial.SetSurfaceType(contactMat,true);
        contactMat.SetTexture("_UnlitColorMap",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Surface/Contact.png"));
        contactMat.SetColor("_UnlitColor",new Color(.037f,.02f,.012f,.85f));
        HDMaterial.ValidateMaterial(contactMat);
        AssetDatabase.CreateAsset(contactMat,mats+"Contact.mat");
        shade.GetComponent<Renderer>().sharedMaterial=contactMat;
        shade.GetComponent<Renderer>().shadowCastingMode=ShadowCastingMode.Off;
        game.contactShadow=shade.transform;
        game.hourHand=room.transform.Find("HourHand");
        game.minuteHand=room.transform.Find("MinuteHand");
        game.hourRest=game.hourHand.rotation;
        game.minuteRest=game.minuteHand.rotation;
        var cafe=Model("Morning");var dinner=Model("Dinner");var bed=Model("Nap");
        var props=new GameObject("Daily").transform;
        foreach(var obj in new[]{cafe,dinner,bed})obj.transform.SetParent(props,false);
        props.rotation=Quaternion.Euler(0,180,0);
        game.nap=bed.GetComponentInChildren<Renderer>().transform;
        var lod=new List<Mesh>();
        foreach(var model in new[]{cat,game.walker.gameObject,bed}){
            var mid=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Models/"+model.name+"Mid.fbx");
            var parts=mid.GetComponentsInChildren<Renderer>(true);
            foreach(var source in model.GetComponentsInChildren<Renderer>(true)){
                var part=source.gameObject==model ? parts.Single() : parts.Single(p=>p.name==source.name);
                Mesh MeshOf(Renderer r)=>r is SkinnedMeshRenderer sk?sk.sharedMesh:r.GetComponent<MeshFilter>().sharedMesh;
                var a=MeshOf(source);var b=MeshOf(part);
                if(a.subMeshCount!=b.subMeshCount||a.blendShapeCount!=b.blendShapeCount||
                    !source.sharedMaterials.Select(m=>m.name).SequenceEqual(part.sharedMaterials.Select(m=>m.name))||
                    Enumerable.Range(0,a.blendShapeCount).Any(j=>a.GetBlendShapeName(j)!=b.GetBlendShapeName(j)))
                    throw new System.Exception("Incompatible LOD "+part.name);
                lod.Add(b);
            }
        }
        game.midCoat=lod.ToArray();
        game.cup=cafe.GetComponentsInChildren<Transform>().First(x=>x.name=="Cup");
        game.drink=cafe.GetComponentsInChildren<Transform>().First(x=>x.name=="Drink");
        game.dinner=dinner;game.food=dinner.transform.Find("Food").gameObject;
        game.restSticks=dinner.transform.Find("RestSticks").gameObject;
        game.rice=dinner.transform.Find("Bite");
        game.rice.gameObject.SetActive(false);
        game.chopsticks=new GameObject("Chopsticks").transform;
        foreach(var sign in new[]{-1,1}){
            var stick=GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            stick.transform.SetParent(game.chopsticks,false);
            stick.transform.localPosition=new Vector3(0,sign*.008f,.026f);
            stick.transform.localRotation=Quaternion.Euler(90+sign*3,0,0);
            stick.transform.localScale=new Vector3(.006f,.115f,.006f);
            stick.GetComponent<Renderer>().sharedMaterial=cache["Bamboo"];
        }
        game.chopsticks.gameObject.SetActive(false);
        bed.SetActive(false);
        game.fans=pc.GetComponentsInChildren<Transform>().Where(t=>t.name.StartsWith("Rotor")).ToArray();
        game.fish=tank.GetComponentsInChildren<Transform>().Where(t=>t.name.StartsWith("Fish")).ToArray();
        game.cat=cat.transform;game.hand=hand.transform;game.care=care.transform;
        game.grip=grip.transform;game.jug=jug.transform;game.typing=typing.transform;game.left=left.transform;
        var town=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Surface/Rooftops.fbx"));
        town.name="Horizon";town.transform.Rotate(Vector3.up,180,Space.World);
        game.horizon=town.GetComponentInChildren<Renderer>();
        game.horizon.shadowCastingMode=ShadowCastingMode.Off;
        game.skies=new[]{"Morning","Evening","Night"}.Select(n=>AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Surface/"+n+".png")).ToArray();
        var skyline=AssetDatabase.LoadAssetAtPath<Material>(mats+"City.mat");
        if(!skyline){skyline=new Material(Shader.Find("HDRP/Unlit"));AssetDatabase.CreateAsset(skyline,mats+"City.mat");}
        skyline.SetTexture("_UnlitColorMap",game.skies[1]);skyline.SetColor("_UnlitColor",new Color(1.78f,1.66f,1.57f));
        HDMaterial.ValidateMaterial(skyline);EditorUtility.SetDirty(skyline);game.horizon.sharedMaterial=skyline;
        game.stream=GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        game.stream.name="Pour";
        game.stream.GetComponent<Renderer>().sharedMaterial=cache["Spring"];
        var pour=Object.Instantiate(game.stream.GetComponent<MeshFilter>().sharedMesh);
        var verts=pour.vertices;
        for(int j=0;j<verts.Length;j++)if(verts[j].y<0){verts[j].x*=.49f;verts[j].z*=.49f;}
        pour.vertices=verts;pour.RecalculateNormals();
        AssetDatabase.CreateAsset(pour,"Assets/Water.asset");
        game.stream.GetComponent<MeshFilter>().sharedMesh=pour;
        var shine=game.stream.GetComponent<Renderer>();
        var clear=new Material(cache["Spring"]);
        HDMaterial.SetSurfaceType(clear,true);clear.SetColor("_BaseColor",new Color(.6f,.855f,.9f,.45f));
        clear.SetColor("_EmissiveColor",new Color(.14f,.28f,.31f));HDMaterial.ValidateMaterial(clear);
        AssetDatabase.CreateAsset(clear,mats+"Pour.mat");shine.sharedMaterial=clear;
        game.stream.SetActive(false);
        game.grains=new Transform[14];
        for(int i=0;i<game.grains.Length;i++){
            var g=GameObject.CreatePrimitive(PrimitiveType.Sphere);
            g.name="Kibble "+i;
            g.transform.localScale=new(.016f,.011f,.014f);
            g.GetComponent<Renderer>().sharedMaterial=cache["Pellet"+(i%3)];
            game.grains[i]=g.transform;g.SetActive(false);
        }
        var kit=Model("Tools");
        kit.transform.rotation=Quaternion.Euler(0,180,0);
        game.tools=kit.transform;
        GameObject ScreenPanel(string name,Vector3 center,float width,float height,float turn,float depth,float gain){
            var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);quad.name=name;
            var orientation=Quaternion.Euler(0,90-turn,0);
            quad.transform.SetPositionAndRotation(center-orientation*Vector3.forward*depth,orientation);
            quad.transform.localScale=new Vector3(width,height,1);
            var file=mats+name+".mat";
            var display=AssetDatabase.LoadAssetAtPath<Material>(file);
            if(!display){display=new Material(Shader.Find("HDRP/Unlit"));AssetDatabase.CreateAsset(display,file);}
            display.SetTexture("_UnlitColorMap",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Models/"+name+".png"));
            display.SetColor("_UnlitColor",new Color(gain,gain,gain));
            HDMaterial.ValidateMaterial(display);EditorUtility.SetDirty(display);
            quad.GetComponent<Renderer>().sharedMaterial=display;return quad;
        }
        ScreenPanel("Dusk",new(2.2f,1.12f,1.57f),.69f,.388125f,0,.0015f,1.83f);
        game.agenda=ScreenPanel("Agenda",new(2.126f,1.12f,2.103f),.3375f,.60f,22,.0015f,1.83f).GetComponent<Renderer>();
        game.workday=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Models/Workday.png");
        game.report=ScreenPanel("Report",new(2.2f,1.12f,1.57f),.69f,.388125f,0,.003f,2.1f);
        ScreenPanel("An",new(-1.448f,.978f,-2.696f),.128f,.192f,-90,.0015f,1.86f);
        game.journal=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Models/Journal.png");
        game.rug=room.GetComponentsInChildren<Renderer>().First(r=>r.sharedMaterial==cache["Room_D8B990"]);
        game.linen=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Surface/rough_linen_Diffuse.jpg");
        game.report.SetActive(false);kit.SetActive(false);
        game.sounds=Directory.GetFiles("Assets/Sound","*.mp3").Select(p=>AssetDatabase.LoadAssetAtPath<AudioClip>(p.Replace('\\','/'))).ToArray();
        hand.SetActive(false);
        void Lamp(string name,Vector3 at,float cd,Color color,bool shadow=false,float range=6){
            var o=new GameObject(name,typeof(Light),typeof(HDAdditionalLightData));
            o.transform.position=at;
            var l=o.GetComponent<Light>();l.type=LightType.Point;l.color=color;l.range=range;l.intensity=cd;
            var data=o.GetComponent<HDAdditionalLightData>();
            data.shapeRadius=range>3?.16f:.052f;
            data.normalBias=.21f;data.slopeBias=.45f;data.shadowNearPlane=.035f;
            l.shadows=shadow?LightShadows.Soft:LightShadows.None;
        }
        Lamp("Cabin light",game.lift.position+new Vector3(0,2.29f,.06f),37,new Color(1,.88f,.74f),false,3.6f);
        Lamp("Landing light",game.lift.position+new Vector3(.26f,2.24f,2.68f),39,new Color(1,.9f,.78f),false,3.4f);
        foreach(var n in new[]{"Cabin light","Landing light"})GameObject.Find(n).transform.SetParent(game.lift,true);
        game.lift.gameObject.SetActive(false);
        var sun=new GameObject("Sun",typeof(Light),typeof(HDAdditionalLightData));
        game.sun=sun.GetComponent<Light>();game.sun.type=LightType.Directional;game.sun.shadows=LightShadows.Soft;
        sun.transform.rotation=Quaternion.LookRotation(new Vector3(.38f,-.44f,-1));
        var solar=sun.GetComponent<HDAdditionalLightData>();solar.angularDiameter=1.8f;
        solar.normalBias=.18f;solar.slopeBias=.45f;
        game.sun.intensity=47;game.sun.color=new Color(1,.78f,.53f);
        Lamp("Paper",new(0,2.21f,-.12f),28,new Color(1,.81f,.61f),true);
        Lamp("Window",new(0,2.05f,2.51f),51,new Color(.61f,.75f,1),true);
        Lamp("Desk",new(1.77f,1.12f,2.335f),4,new Color(1,.77f,.48f),false,1.7f);
        Lamp("Aqua",new(-2.247f,1.257f,-.015f),2.65f,new Color(.68f,.97f,1),false,.81f);
        Lamp("Tank glow",new(-1.985f,1.04f,-.02f),1.5f,new Color(.26f,.74f,1),false,1.62f);
        Lamp("Computer",new(1.885f,.99f,.855f),.53f,new Color(.42f,.66f,1),false,.72f);
        Lamp("Tray",new(-1.6f,.83f,-1.17f),4,new Color(1,.9f,.78f),false,1.65f);
        Lamp("Litter bounce",new(-1.76f,.86f,-2.24f),5,new Color(1,.93f,.82f),true,1.25f);
        Lamp("Breakfast",new(1.78f,1.46f,-.51f),4,new Color(1,.88f,.71f),false,1.35f);
        Lamp("Sill bounce",new(-.28f,.72f,1.97f),5,new Color(1,.94f,.82f),false,1.2f);
        Lamp("Bed",new(-2.06f,1.14f,1.96f),6,new Color(1,.72f,.43f),false,2);
        Lamp("Entry",new(.07f,1.97f,-2.18f),18,new Color(1,.89f,.78f));
        Lamp("Bounce",new(-.42f,.65f,-.88f),18,new Color(1,.92f,.85f),false,1.72f);
        Lamp("Catch",new(.28f,.52f,-.55f),3.7f,new Color(.75f,.85f,1),false,.93f);
        Lamp("Rim",new(.63f,.98f,.66f),10,new Color(.7f,.85f,1),false,2.1f);
        Lamp("Fill",new(-1.31f,1.73f,-.41f),14,new Color(1,.88f,.77f));
        Lamp("Kitchen",new(1.75f,1.52f,-1.53f),10,new Color(1,.82f,.64f),false,2.2f);
        foreach(float x in new[]{-7.651f,-6.16f,-4.525f,-2.89f,-1.399f})
            Lamp("Shop lamp",new(160+x,2.13f,4.329f),26,new Color(1,.87f,.69f),false,3.7f);
        Lamp("Porch",new(160,2.58f,-3.29f),51,new Color(1,.77f,.54f),false,4);
        Lamp("Pond",new(166.82f,2.11f,1),42,new Color(.75f,.89f,1),false,4.5f);
        Lamp("Bench",new(163.65f,3.1f,3),61,new Color(1,.81f,.57f),false,6);
        var v=new GameObject("Light",typeof(Volume)).GetComponent<Volume>();v.isGlobal=true;v.priority=10;game.roomLight=v;
        var p=ScriptableObject.CreateInstance<VolumeProfile>();
        var sky=p.Add<VisualEnvironment>();sky.skyType.Override(0);sky.skyAmbientMode.Override(SkyAmbientMode.Dynamic);
        var outdoor=p.Add<HDRISky>();outdoor.hdriSky.Override(AssetDatabase.LoadAssetAtPath<Cubemap>("Assets/Surface/Courtyard.hdr"));
        if(!outdoor.hdriSky.value||!game.bag||!game.orange||game.koi.Length!=12)throw new System.Exception("Missing courtyard model or sky");
        p.Add<Fog>().enabled.Override(false);
        var e=p.Add<Exposure>();e.mode.Override(ExposureMode.Fixed);e.fixedExposure.Override(2.25f);
        var gi=p.Add<GlobalIllumination>();gi.enable.Override(true);gi.fullResolutionSS.Override(false);
        var reflections=p.Add<ScreenSpaceReflection>();reflections.enabled.Override(true);reflections.reflectSky.Override(false);
        var contact=p.Add<ContactShadows>();contact.enable.Override(true);contact.length.Override(.12f);contact.opacity.Override(.66f);
        var shadows=p.Add<HDShadowSettings>();shadows.maxShadowDistance.Override(14);
        var focus=p.Add<DepthOfField>();focus.focusMode.Override(DepthOfFieldMode.Manual);
        focus.nearFocusStart.Override(.04f);focus.nearFocusEnd.Override(.18f);focus.farFocusStart.Override(7);focus.farFocusEnd.Override(220);
        p.Add<Tonemapping>().mode.Override(TonemappingMode.ACES);
        p.Add<Bloom>().intensity.Override(.075f);
        var ao=p.Add<ScreenSpaceAmbientOcclusion>();ao.intensity.Override(1.25f);ao.radius.Override(.27f);
        p.Add<Vignette>().intensity.Override(.17f);
        AssetDatabase.CreateAsset(p,"Assets/Apartment.asset");
        foreach(var c in p.components)AssetDatabase.AddObjectToAsset(c,p);
        v.sharedProfile=p;
        AssetDatabase.SaveAssets();
        EditorSceneManager.SaveScene(s,scene);
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(scene,true)};
    }
    public static void Preview(){
        Create();
        var cam=Camera.main;
        var rt=new RenderTexture(1280,720,24,RenderTextureFormat.ARGB32);
        cam.targetTexture=rt;
        var img=new Texture2D(1280,720,TextureFormat.RGB24,false);
        foreach(var shot in new[]{"Home","Muc"}){
            if(shot=="Muc"){cam.transform.position=new(.14f,.47f,-.66f);cam.transform.LookAt(new Vector3(0,.31f,0));}
            for(int i=0;i<4;i++)cam.Render();
            RenderTexture.active=rt;img.ReadPixels(new Rect(0,0,1280,720),0,0);img.Apply();
            File.WriteAllBytes("Art/"+shot+".png",img.EncodeToPNG());
        }
        cam.targetTexture=null;RenderTexture.active=null;rt.Release();
    }
    public static void Build(){
        Preview();
        Player();
    }
    public static void Player(){
        HomeCheck.Run();
        PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64,false);
        PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64,new[]{GraphicsDeviceType.Direct3D11});
        PlayerSettings.fullScreenMode=FullScreenMode.Windowed;
        PlayerSettings.defaultScreenWidth=1600;PlayerSettings.defaultScreenHeight=900;
        var r=BuildPipeline.BuildPlayer(new[]{scene},"Build/Muc.exe",BuildTarget.StandaloneWindows64,BuildOptions.None);
        if(r.summary.result!=BuildResult.Succeeded)throw new System.Exception(r.summary.result.ToString());
    }
}


