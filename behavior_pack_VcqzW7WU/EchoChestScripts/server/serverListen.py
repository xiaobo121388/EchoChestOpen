# -*- coding: utf-8 -*-

from .. import modConfig
from baseServer import (
    BaseServer, Listen, CF, LID, serverApi
)
experience_bottle = {'count': 1, 'newItemName': 'minecraft:experience_bottle', 'isDiggerItem': False, 'enchantData': [], 'durability': 0, 'itemId': 384, 'customTips': '', 'extraId': '', 'newAuxValue': 0, 'modEnchantData': [], 'modId': '', 'userData': None, 'modItemId': '', 'itemName': 'minecraft:experience_bottle', 'auxValue': 0, 'showInHand': True}

class ServerListen(BaseServer):

    def __init__(self, namespace, systemName):
        BaseServer.__init__(self, namespace, systemName)
        self.itemBlackList = []
        self.OpeningChest = {}
    def NotifyOpenChest(self, args):
        pos = args["pos"]
        pid = args["pid"]
        self.OpeningChest[pid] = pos
    def NotifyCloseChest(self, args):
        pos = args["pos"]
        pid = args["pid"]
        if pid in self.OpeningChest:
            del self.OpeningChest[pid]
    
    
    @Listen("ItemPullOutCustomContainerServerEvent")
    def ItemPullOutCustomContainerServerEvent(self, args):
        """物品被从自定义容器中取出时触发"""
        print("ItemPullOutCustomContainerServerEvent", args)
        collectionName = args["collectionName"]
        collectionIndex = args["collectionIndex"]
        # if collectionName != "回声箱子":
        #     return
        if collectionIndex == 24:
            args["cancel"] = True
    @Listen("ItemPushInCustomContainerServerEvent")
    def ItemPushInCustomContainerServerEvent(self, args):
        """物品被放入自定义容器时触发"""
        print("ItemPushInCustomContainerServerEvent", args)
        collectionName = args["collectionName"]
        collectionIndex = args["collectionIndex"]
        # if collectionName != "回声箱子":
        #     return
        if collectionIndex != 24:
            return
        itemDict = args["itemDict"]
        print("ItemPushInCustomContainerServerEvent", itemDict)
        if not (itemDict and itemDict["newItemName"] == "minecraft:glass_bottle" and itemDict["newAuxValue"] == 0):
            args["cancel"] = True
    @Listen("PlayerTryPutCustomContainerItemServerEvent")
    def PlayerTryPutCustomContainerItemServerEvent(self, args):
        """玩家尝试放入自定义容器物品时触发"""
        print("PlayerTryPutCustomContainerItemServerEvent", args)
        collectionName = args["collectionName"]
        collectionIndex = args["collectionIndex"]
        # if collectionName != "回声箱子":
        #     return
        if collectionIndex != 24:
            return
        itemDict = args["itemDict"]
        print("PlayerTryPutCustomContainerItemServerEvent", itemDict)
        if not (itemDict and itemDict["newItemName"] == "minecraft:glass_bottle" and itemDict["newAuxValue"] == 0):
            args["cancel"] = True

    def TpEffect(self, entity, pos):
        entityPos = CF.CreatePos(entity).GetPos()
        self.BroadcastToAllClient("PlayTpEffect", {"from": entityPos, "to": pos, "entity": entity})
    @Listen("ServerBlockEntityTickEvent")
    def ServerBlockEntityTickEvent(self, args):
        blockName = args["blockName"]
        if blockName != "echo_chest:echo_chest":
            return

        dimension = args["dimension"]
        pos = (args["posX"], args["posY"], args["posZ"])
        entity_list = CF.CreateGame(LID).GetEntitiesInSquareArea(
            None,
            (pos[0]-8, pos[1]-8, pos[2]-8),
            (pos[0]+8, pos[1]+8, pos[2]+8),
            dimension
        )
        blockEntitycomp = CF.CreateBlockInfo(LID)
        blockEntityData = blockEntitycomp.GetBlockEntityData(dimension, pos)
        exData = blockEntityData.setdefault("exData", {})
        if "exp" in exData:
            all_ex = exData["exp"]["__value__"]
        else:
            all_ex = 0
        for entity in entity_list:
            
            if entity in self.itemBlackList:
                continue
            eid_type = CF.CreateEngineType(entity).GetEngineTypeStr()
            if eid_type == "minecraft:xp_orb":
                self.BroadcastToAllClient("SetChestMolang",{"pos":pos,"states":1})
                orb_ex = CF.CreateExp(entity).GetOrbExperience()
                if blockEntityData:
                    
                    if "exp" in exData:
                        if exData["exp"]["__value__"] >= 1024*7:
                            self.itemBlackList.append(entity)
                            continue
                        exData["exp"]["__value__"] += orb_ex
                        all_ex = exData["exp"]["__value__"]
                    else:
                        exData["exp"] = {"__type__": 3, "__value__": orb_ex}
                        all_ex = exData["exp"]["__value__"]
                    blockEntitycomp.SetBlockEntityData(dimension, pos, blockEntityData)
                    self.TpEffect(entity, (pos[0]+0.5, pos[1], pos[2]+0.5))
                    self.DestroyEntity(entity)
            elif eid_type == "minecraft:item":
                self.BroadcastToAllClient("SetChestMolang",{"pos":pos,"states":1})
                itemDict = CF.CreateItem(LID).GetDroppedItem(entity, True)
                self._try_merge_item(itemDict, pos, dimension, entity)
        self.BroadcastToAllClient("SetChestMolang",{"pos":pos,"states":0})
        if all_ex >= 7:
            boxItemDict = CF.CreateItem(LID).GetContainerItem(pos, 24, dimension, True)
            if boxItemDict:
                bottle_count = boxItemDict["count"]
                can_add = min(bottle_count, all_ex // 7)
                all_ex -= can_add * 7
                exData["exp"]["__value__"] = all_ex
                blockEntitycomp.SetBlockEntityData(dimension, pos, blockEntityData)
                exp_bottle = experience_bottle.copy()
                exp_bottle["count"] = can_add
                suc = self._try_merge_item(exp_bottle, pos, dimension)
                boxItemDict["count"] -= can_add
                print("boxItemDict", boxItemDict)
                x=CF.CreateItem(LID).SpawnItemToContainer(boxItemDict, 24, pos, dimension)
                print("x", x)
        
        for pid ,open_pos in self.OpeningChest.items():
            if open_pos == pos:
                self.CallClient(pid, "GetExpData",{"exp": all_ex}) 
    def _try_merge_item(self, itemDict, pos, dimension, entity=-1):
        itemCount = itemDict["count"]
        itemInfo = CF.CreateItem(LID).GetItemBasicInfo(itemDict["newItemName"], itemDict["newAuxValue"])
        maxStackSize = itemInfo["maxStackSize"]

        def can_merge(dict1, dict2):
            # 除了count字段外，其他完全相同才可合堆
            keys1 = set(dict1.keys()) - {"count"}
            keys2 = set(dict2.keys()) - {"count"}
            if keys1 != keys2:
                return False
            for k in keys1:
                if dict1[k] != dict2[k]:
                    return False
            return True

        # 尝试合并到已有物品
        for i in range(24):
            boxItemDict = CF.CreateItem(LID).GetContainerItem(pos, i, dimension, True)
            if not boxItemDict:
                # 空格子，直接放入
                if itemCount > 0:
                    itemDict["count"] = itemCount
                    print 1
                    CF.CreateItem(LID).SpawnItemToContainer(itemDict, i, pos, dimension)
                    self.TpEffect(entity, (pos[0]+0.5, pos[1], pos[2]+0.5))
                    self.DestroyEntity(entity)
                return True
            if can_merge(itemDict, boxItemDict):
                print 2
                boxItemCount = boxItemDict["count"]
                space = maxStackSize - boxItemCount
                if space > 0:
                    to_add = min(space, itemCount)
                    boxItemDict["count"] = boxItemCount + to_add
                    print 2
                    CF.CreateItem(LID).SpawnItemToContainer(boxItemDict, i, pos, dimension)
                    itemCount -= to_add
                    if itemCount == 0:
                        self.TpEffect(entity, (pos[0]+0.5, pos[1], pos[2]+0.5))
                        self.DestroyEntity(entity)
                        return True
        # 如果还有剩余，尝试放到空格
        for i in range(24):
            boxItemDict = CF.CreateItem(LID).GetContainerItem(pos, i, dimension, True)
            if not boxItemDict and itemCount > 0:
                itemDict["count"] = itemCount
                print 3
                CF.CreateItem(LID).SpawnItemToContainer(itemDict, i, pos, dimension)
                self.TpEffect(entity, (pos[0]+0.5, pos[1], pos[2]+0.5))
                self.DestroyEntity(entity)
                return True
        # 如果走到这里，说明箱子已满且无法合并，物品无法放入，实体换新
        self.DestroyEntity(entity)
        itemEntityId = self.CreateEngineItemEntity(itemDict, dimension, (pos[0]+0.5, pos[1]+1.2, pos[2]+0.5))
        self.itemBlackList.append(itemEntityId)
        return False
    def Update(self):
        pass
    def Destroy(self):
        """持久化服务的数据"""
        pass
    def Destroy(self):
        """持久化服务的数据"""
        pass
