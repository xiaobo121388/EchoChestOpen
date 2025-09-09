# -*- coding: utf-8 -*-

from .. import modConfig
from baseClient import (
    BaseClient, Listen, CF, LID, PID, clientApi
)
NativeScreenManager = clientApi.GetNativeScreenManagerCls()

class ClientListen(BaseClient):

    def __init__(self, namespace, systemName):
        BaseClient.__init__(self, namespace, systemName)
        NativeScreenManager.instance().RegisterScreenProxy(
            "echo_chest.EchoChestMain", modConfig.UI_BASE_PATH + 
            "EchoChestScreen.EchoChestScreen"
        )
        self.uiNode = None
        self.isPlayerOpening = {}
        self.OpenChestPos = None
        self.exp = 0
        self.OpenTime = {}
        self.ListenForEvent(modConfig.MOD_NAME, modConfig.SERVER_SYSTEM, "SetChestMolang", self, self.SetChestMolang)
    @Listen("ClientBlockUseEvent")
    def ClientBlockUseEvent(self, args):
        """玩家使用方块时触发"""
        block_name = args["blockName"]
        if block_name != "echo_chest:echo_chest":
            return
        x = args["x"]
        y = args["y"]
        z = args["z"]
        self.OpenChestPos = (x, y, z)
    def GetExpData(self, args):
        if not self.uiNode:
            return
        self.exp = args["exp"]
    def getUINode(self, uiNode):
        self.SetChestMolang({"pos":self.OpenChestPos,"states":1})
        self.isPlayerOpening[self.OpenChestPos] = True
        self.uiNode = uiNode
        self.CallServer("NotifyOpenChest", {"pos":self.OpenChestPos,"pid":PID})
    def destroyUINode(self):

        self.isPlayerOpening[self.OpenChestPos] = False
        self.SetChestMolang({"pos":self.OpenChestPos,"states":0})
        self.uiNode = None
        self.CallServer("NotifyCloseChest", {"pos":self.OpenChestPos,"pid":PID})
    def SetChestMolang(self, args):
        pos = args["pos"]
        states = args["states"]
        if self.isPlayerOpening.get(pos, False) and states == 0:
            return
        if self.OpenTime.get(pos, 0) < 0.25 and states == 0:
            return
        if states == 1:
            print("SetChestMolang", args)
            self.OpenTime[pos] = 0.0
            comp = CF.CreateParticleSystem(None)
            parId = comp.Create("minecraft:sculk_charge_particle")
            comp.BindEntity(parId, PID, "", (0, 0, 0), (0, 0, 0))
            comp.SetVariable(parId, "variable.direction.x", float(pos[0])) 
            comp.SetVariable(parId, "variable.direction.y", float(pos[1])) 
            comp.SetVariable(parId, "variable.direction.z", float(pos[2]))
            comp.SetVariable(parId, "variable.x", float(pos[0])) 
            comp.SetVariable(parId, "variable.y", float(pos[1])) 
            comp.SetVariable(parId, "variable.z", float(pos[2]))
            comp.SetVariable(parId, "variable.rotation", 0.0)
        block_comp = CF.CreateBlockInfo(LID)
        block_comp.SetBlockEntityMolangValue(pos, "variable.mod_states", float(states))
    def Update(self):
        for pos in self.OpenTime:
            self.OpenTime[pos] += 0.3333

    
