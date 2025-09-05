# -*- coding: utf-8 -*-

from mod.common.mod import Mod


@Mod.Binding(name="Script_NeteaseModKl5l6deb", version="0.0.1")
class Script_NeteaseModKl5l6deb(object):

    def __init__(self):
        pass

    @Mod.InitServer()
    def Script_NeteaseModKl5l6debServerInit(self):
        pass

    @Mod.DestroyServer()
    def Script_NeteaseModKl5l6debServerDestroy(self):
        pass

    @Mod.InitClient()
    def Script_NeteaseModKl5l6debClientInit(self):
        pass

    @Mod.DestroyClient()
    def Script_NeteaseModKl5l6debClientDestroy(self):
        pass
