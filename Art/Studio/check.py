import bpy,addon_utils
print(bpy.app.version_string,bpy.data.filepath)
print("Add-on paths",addon_utils.paths())
print("Human addons",[(m.__name__,m.bl_info.get("name")) for m in addon_utils.modules() if any(s in (m.__name__+str(m.bl_info.get("name"))).lower().replace("-","").replace("_","") for s in ("mb lab","mblab","makehuman","human","mpfb","humgen","blender_mcp"))])
print("Enabled",list(bpy.context.preferences.addons.keys()))
prefs=bpy.context.preferences.addons["cycles"].preferences
print("Devices",[[d.name,d.type] for d in prefs.get_devices_for_type("OPTIX")])
