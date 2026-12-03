#copy to plugin folder
#import maya.cmds as mc
#grp = mc.createNode("transform", name="vpHud_grp")
#shape = mc.createNode("vpHudTextV1", name="vpHudShape", parent=grp)


import maya.api.OpenMaya as om2
import maya.api.OpenMayaUI as omui2
import maya.api.OpenMayaRender as omr2
import maya.cmds as cmds
import os

def maya_useNewAPI():
    pass

NODE_NAME = "vpHudTextV1"
NODE_ID = om2.MTypeId(0x0013859C)
DRAW_DB = "drawdb/geometry/vpHudTextV1"
DRAW_REG = "vpHudTextV1Reg"
PLUGIN_NAME = "viewport_hud_v1"

class HudTextNode(omui2.MPxLocatorNode):
    aDisplayText = None
    aPosX = None
    aPosY = None
    aFontSize = None
    aColorR = None
    aColorG = None
    aColorB = None
    aColorA = None

    def __init__(self):
        super(HudTextNode, self).__init__()

    @staticmethod
    def creator():
        return HudTextNode()

    @staticmethod
    def initialize():
        tAttr = om2.MFnTypedAttribute()
        HudTextNode.aDisplayText = tAttr.create(
            "displayText", "dt", om2.MFnData.kString,
            om2.MFnStringData().create("Hello World"))
        tAttr.keyable = True
        HudTextNode.addAttribute(HudTextNode.aDisplayText)

        n1 = om2.MFnNumericAttribute()
        HudTextNode.aPosX = n1.create("positionX", "px", om2.MFnNumericData.kInt, 30)
        n1.keyable = True
        n1.setMin(0)
        n1.setMax(9999)
        HudTextNode.addAttribute(HudTextNode.aPosX)

        n2 = om2.MFnNumericAttribute()
        HudTextNode.aPosY = n2.create("positionY", "py", om2.MFnNumericData.kInt, 50)
        n2.keyable = True
        n2.setMin(0)
        n2.setMax(9999)
        HudTextNode.addAttribute(HudTextNode.aPosY)

        n3 = om2.MFnNumericAttribute()
        HudTextNode.aFontSize = n3.create("fontSize", "fs", om2.MFnNumericData.kInt, 24)
        n3.keyable = True
        n3.setMin(8)
        n3.setMax(200)
        HudTextNode.addAttribute(HudTextNode.aFontSize)

        n4 = om2.MFnNumericAttribute()
        HudTextNode.aColorR = n4.create("colorR", "cr", om2.MFnNumericData.kFloat, 1.0)
        n4.keyable = True
        n4.setMin(0.0)
        n4.setMax(1.0)
        HudTextNode.addAttribute(HudTextNode.aColorR)

        n5 = om2.MFnNumericAttribute()
        HudTextNode.aColorG = n5.create("colorG", "cg", om2.MFnNumericData.kFloat, 0.85)
        n5.keyable = True
        n5.setMin(0.0)
        n5.setMax(1.0)
        HudTextNode.addAttribute(HudTextNode.aColorG)

        n6 = om2.MFnNumericAttribute()
        HudTextNode.aColorB = n6.create("colorB", "cb", om2.MFnNumericData.kFloat, 0.3)
        n6.keyable = True
        n6.setMin(0.0)
        n6.setMax(1.0)
        HudTextNode.addAttribute(HudTextNode.aColorB)

        n7 = om2.MFnNumericAttribute()
        HudTextNode.aColorA = n7.create("colorAlpha", "ca", om2.MFnNumericData.kFloat, 1.0)
        n7.keyable = True
        n7.setMin(0.0)
        n7.setMax(1.0)
        HudTextNode.addAttribute(HudTextNode.aColorA)


class HudTextData(om2.MUserData):
    def __init__(self):
        super(HudTextData, self).__init__(False)
        self.text = "Hello World"
        self.posX = 30
        self.posY = 50
        self.fontSize = 24
        self.color = om2.MColor((1.0, 0.85, 0.3, 1.0))


class HudTextDraw(omr2.MPxDrawOverride):
    def __init__(self, obj):
        super(HudTextDraw, self).__init__(obj, None, True)

    @staticmethod
    def creator(obj):
        return HudTextDraw(obj)

    def supportedDrawAPIs(self):
        return omr2.MRenderer.kAllDevices

    def hasUIDrawables(self):
        return True

    def isBounded(self, *a):
        return False

    def boundingBox(self, *a):
        return om2.MBoundingBox()

    def prepareForDraw(self, objPath, cameraPath, frameContext, oldData):
        data = oldData if isinstance(oldData, HudTextData) else HudTextData()
        dep = om2.MFnDependencyNode(objPath.node())
        try:
            data.text = dep.findPlug("displayText", False).asString()
        except Exception:
            pass
        try:
            data.posX = dep.findPlug("positionX", False).asInt()
        except Exception:
            pass
        try:
            data.posY = dep.findPlug("positionY", False).asInt()
        except Exception:
            pass
        try:
            data.fontSize = dep.findPlug("fontSize", False).asInt()
        except Exception:
            pass
        try:
            r = dep.findPlug("colorR", False).asFloat()
            g = dep.findPlug("colorG", False).asFloat()
            b = dep.findPlug("colorB", False).asFloat()
            a = dep.findPlug("colorAlpha", False).asFloat()
            data.color = om2.MColor((r, g, b, a))
        except Exception:
            pass
        return data

    def addUIDrawables(self, objPath, drawManager, frameContext, data):
        if not isinstance(data, HudTextData) or not data.text:
            return
        drawManager.beginDrawable()
        drawManager.setColor(data.color)
        drawManager.setFontSize(data.fontSize)
        lines = data.text.split("\n")
        lh = data.fontSize + 6
        for i, line in enumerate(lines):
            pos = om2.MPoint(data.posX, data.posY + i * lh, 0)
            drawManager.text2d(pos, line, alignment=omr2.MUIDrawManager.kLeft)
        drawManager.endDrawable()


def initializePlugin(plugin):
    fn = om2.MFnPlugin(plugin, "VpHudText", "1.0")
    fn.registerNode(NODE_NAME, NODE_ID, HudTextNode.creator,
                    HudTextNode.initialize, om2.MPxNode.kLocatorNode, DRAW_DB)
    omr2.MDrawRegistry.registerDrawOverrideCreator(
        DRAW_DB, DRAW_REG, HudTextDraw.creator)


def uninitializePlugin(plugin):
    omr2.MDrawRegistry.deregisterDrawOverrideCreator(DRAW_DB, DRAW_REG)
    om2.MFnPlugin(plugin).deregisterNode(NODE_ID)


def create(name="vpHud"):
    grp_name = name + "_grp"
    shape_name = name + "Shape"
    if cmds.objExists(grp_name):
        cmds.warning("[HUD v1] already exists.")
        return shape_name
    grp = cmds.createNode("transform", name=grp_name)
    shape = cmds.createNode(NODE_NAME, name=shape_name, parent=grp)
    cmds.select(clear=True)
    print("[HUD v1] Created " + shape)
    return shape


def remove(name="vpHud"):
    grp_name = name + "_grp"
    if cmds.objExists(grp_name):
        cmds.delete(grp_name)
    print("[HUD v1] Removed.")
