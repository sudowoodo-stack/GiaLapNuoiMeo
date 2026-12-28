from math import sin, cos

def swim(obj,length,fin_root):
    basis=obj.shape_key_add(name='Basis')
    # Bend successive sections around a constant-radius spine. Leave the skull rigid.
    for name,pivot,angle in [('Bend',.10,.36),('Tail',-.30,.66)]:
        for side,sign in [('L',-1),('R',1)]:
            key=obj.shape_key_add(name=name+side,from_mix=False)
            radius=(pivot+.58)*length/angle
            for point in key.data:
                x,y,z=point.co
                t=(pivot*length-y)/radius
                if t<=0:continue
                point.co.x=x*cos(t)+sign*radius*(1-cos(t))
                point.co.y=pivot*length-(radius-sign*x)*sin(t)
    key=obj.shape_key_add(name='Fin',from_mix=False)
    for point in key.data:
        x,y,z=point.co
        span=max(0,abs(x)-fin_root)
        point.co.x-=.22*span*(1 if x>0 else -1)
        point.co.y-=.24*span
        point.co.z+=.64*span
    for key in obj.data.shape_keys.key_blocks[1:]:
        assert any((a.co-b.co).length>length*.01 for a,b in zip(basis.data,key.data)),(obj.name,key.name)
