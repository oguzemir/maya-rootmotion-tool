import maya.cmds as cmds

def timeline_range():
    start = cmds.playbackOptions(q=True, min=True)
    end   = cmds.playbackOptions(q=True, max=True)
    return (start, end)

def bake(objects):
    if not objects:
        return
    start, end = timeline_range()
    cmds.bakeResults(
        objects,
        t=(start, end),
        simulation=True,
        sampleBy=1,
        oversamplingRate=1,
        disableImplicitControl=True,
        preserveOutsideKeys=False,
        sparseAnimCurveBake=False,
        removeBakedAttributeFromLayer=False,
        removeBakedAnimFromLayer=False,
        bakeOnOverrideLayer=False,
        minimizeRotation=True,
        controlPoints=False,
        shape=False
    )

def delete_keys(obj):
    if not obj or not cmds.objExists(obj):
        return
    start, end = timeline_range()
    try:
        cmds.cutKey(obj, t=(start, end), option="keys")
    except:
        pass

def ensure_exists(jnt_name, label):
    if not cmds.objExists(jnt_name):
        cmds.warning(u"[Warning] {} not found: {}".format(label, jnt_name))
        raise RuntimeError(u"{} not found".format(label))

def unique_locator(name):
    loc = cmds.spaceLocator(n=name)[0]
    return loc

# ---------- Main Process ----------
def run_chain(pelvis_jnt, root_jnt, up_axis="Y"):
    ensure_exists(pelvis_jnt, "Pelvis")
    ensure_exists(root_jnt,   "Root")

    created_locs = []

    A = unique_locator("A_loc")
    created_locs.append(A)
    ac = cmds.parentConstraint(pelvis_jnt, A, mo=False)[0]
    bake([A])
    if cmds.objExists(ac):
        cmds.delete(ac)

    delete_keys(pelvis_jnt)
    cmds.parentConstraint(A, pelvis_jnt, mo=False)

    B = unique_locator("B_loc")
    created_locs.append(B)
    cmds.pointConstraint(A, B, mo=False)

    C = unique_locator("C_loc")
    created_locs.append(C)
    cmds.xform(C, ws=True, t=(0.0, 0.0, 0.0))

    if up_axis.upper() == "Y":
        cmds.pointConstraint(B, C, mo=True, skip=["y"])
    else:
        cmds.pointConstraint(B, C, mo=True, skip=["z"])

    delete_keys(root_jnt)
    cmds.parentConstraint(C, root_jnt, mo=False)

    cmds.select(clear=True)
    cmds.select(root_jnt, hi=True)
    sel = cmds.ls(sl=True) or []
    bake(sel)

    for loc in created_locs:
        if cmds.objExists(loc):
            cons = cmds.listRelatives(loc, type="constraint", ad=True) or []
            if cons:
                try:
                    cmds.delete(cons)
                except:
                    pass
    alive = [l for l in created_locs if cmds.objExists(l)]
    if alive:
        cmds.delete(alive)

    cmds.select(clear=True)
    cmds.inViewMessage(amg=u"<hl>Process completed.</hl>", pos='midCenter', fade=True)

def build_ui():
    win = "PelvisRootChainWin"
    if cmds.window(win, exists=True):
        cmds.deleteUI(win, window=True)

    win = cmds.window(win, title="Rootmotion Tool | Oguz Emir", sizeable=False, mnb=False, mxb=False)
    col = cmds.columnLayout(adj=True, rs=6, columnAlign="center", columnAttach=("both", 10))

    cmds.text(l="Pelvis and Root joint names:")
    pelvis_tf = cmds.textFieldGrp(l="Pelvis Joint: ", text="pelvis", cw2=(100,200))
    root_tf   = cmds.textFieldGrp(l="Root Joint:   ", text="root",   cw2=(100,200))

    up_axis_menu = cmds.optionMenuGrp(l="Up Axis?", cw2=(100,200))
    cmds.menuItem(l="Y")
    cmds.menuItem(l="Z")

    def _on_exec(*_):
        pelvis = cmds.textFieldGrp(pelvis_tf, q=True, text=True).strip()
        root   = cmds.textFieldGrp(root_tf,   q=True, text=True).strip()
        up_axis = cmds.optionMenuGrp(up_axis_menu, q=True, v=True)
        try:
            run_chain(pelvis, root, up_axis)
            cmds.inViewMessage(amg=u"<hl>Finished.</hl>", pos='midCenter', fade=True)
        except RuntimeError as e:
            cmds.warning(u"Stopped: {}".format(e))
        except Exception as e:
            cmds.warning(u"Unexpected error: {}".format(e))

    cmds.button(l="Convert Rootmotion", h=32, c=_on_exec)
    cmds.separator(h=8, style="none")
    cmds.showWindow(win)


# --------- Startup message ---------
cmds.inViewMessage(amg=u"<hl>Rootmotion Tool by Oguz Emir</hl>", pos='midCenter', fade=True)

build_ui()