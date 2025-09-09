# -*- coding: utf-8 -*-

import mod.client.extraClientApi as clientApi
from ... import modConfig
CustomUIScreenProxy = clientApi.GetUIScreenProxyCls()
ViewBinder = clientApi.GetViewBinderCls()
ViewRequest = clientApi.GetViewViewRequestCls()
CF = clientApi.GetEngineCompFactory()
LID = clientApi.GetLevelId()



class EchoChestScreen(CustomUIScreenProxy):

    def __init__(self, screenName, screenNode):
        CustomUIScreenProxy.__init__(self, screenName, screenNode)
        self.CT = clientApi.GetSystem(modConfig.MOD_NAME, modConfig.CLIENT_SYSTEM)
        

    def OnCreate(self):
        print("PauseScreenProxy Create")
        self.uiNode = self.GetScreenNode()
        self.CT.getUINode(self.uiNode)
        CF.CreateGame(LID).AddTimer(0.1, self.ChangeGridPos,{})

    def ChangeGridPos(self,args=None):
        bottle_path = "variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel/root_panel/common_panel/bg_image/echo_chest/echo_chest_container_grid(0)/echo_chest_grid_item25"
        pos = (-31, 52)
        baseUIControl = self.uiNode.GetBaseUIControl(bottle_path)
        baseUIControl.SetPosition(pos)
        childNode = self.uiNode.CreateChildControl("brewing_stand.bottle_empty_image", "item_cell_overlay_ref", baseUIControl, True)
    def OnDestroy(self):
        self.CT.destroyUINode()
        
    def OnTick(self):
        all_ex = self.CT.exp
        progressBarPath = "variables_button_mappings_and_controls/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel/root_panel/common_panel/bg_image/echo_chest/progress_bar"
        progressBarUIControl = self.uiNode.GetBaseUIControl(progressBarPath).asProgressBar()
        progressBarUIControl.SetValue(all_ex/ (128*7.0))


