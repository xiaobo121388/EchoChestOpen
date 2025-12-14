# -*- coding: utf-8 -*-
import math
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
        self.ListenForEvent(modConfig.MOD_NAME, modConfig.SERVER_SYSTEM, "PlayTpEffect", self, self.PlayTpEffect)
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
        CF.CreateCustomAudio(LID).PlayCustomMusic("random.chestclosed", (0,0,0), 1, 1, False, PID)
        self.CallServer("NotifyCloseChest", {"pos":self.OpenChestPos,"pid":PID})
    def SetChestMolang(self, args):
        pos = args["pos"]
        states = args["states"]
        if self.isPlayerOpening.get(pos, False) and states == 0:
            return
        if self.OpenTime.get(pos, 0) < 0.25 and states == 0:
            return
        if states == 1:
            CF.CreateCustomAudio(LID).PlayCustomMusic("random.chestopen", pos, 1, 1, False, None)
            self.OpenTime[pos] = 0.0
        block_comp = CF.CreateBlockInfo(LID)
        block_comp.SetBlockEntityMolangValue(pos, "variable.mod_states", float(states))
    @staticmethod
    def calc_unit_vector(from_pos, to_pos):
        """
        计算 from_pos 指向 to_pos 的单位向量
        :param from_pos: (x1, y1, z1)
        :param to_pos: (x2, y2, z2)
        :return: 单位向量 (dx, dy, dz)
        """
        dx = to_pos[0] - from_pos[0]
        dy = to_pos[1] - from_pos[1]
        dz = to_pos[2] - from_pos[2]
        length = math.sqrt(dx*dx + dy*dy + dz*dz)
        if length == 0:
            return (0.0, 0.0, 0.0)
        return (dx/length, dy/length, dz/length)
    @staticmethod
    def calc_distance(from_pos, to_pos):
        """
        计算 from_pos 到 to_pos 的距离
        :param from_pos: (x1, y1, z1)
        :param to_pos: (x2, y2, z2)
        :return: 距离（float）
        """
        dx = to_pos[0] - from_pos[0]
        dy = to_pos[1] - from_pos[1]
        dz = to_pos[2] - from_pos[2]
        return math.sqrt(dx*dx + dy*dy + dz*dz)
    def PlayTpEffect(self, args):   
        from_pos = args["from"]
        to_pos = args["to"]
        distance = self.calc_distance(from_pos, to_pos)
        speed = distance / 0.5  # 假设粒子在0.5秒内到达目标位置
        unit_vector = self.calc_unit_vector(from_pos, to_pos)
        Particlecomp = CF.CreateParticleSystem(None)
        parId = Particlecomp.Create("echo_chest:sculk_charge_particle")
        Particlecomp.SetPos(parId,from_pos)
        Particlecomp.SetVariable(parId, "variable.x", float(unit_vector[0])) 
        Particlecomp.SetVariable(parId, "variable.speed", float(speed)) 
        Particlecomp.SetVariable(parId, "variable.y", float(unit_vector[1])) 
        Particlecomp.SetVariable(parId, "variable.z", float(unit_vector[2]))
    def Update(self):
        for pos in self.OpenTime:
            self.OpenTime[pos] += 0.3333

    
