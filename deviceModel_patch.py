# -*- coding: utf-8 -*-
"""设备指纹：必须与本人历史记录一致，否则服务端判"他人登录账号"作弊。

历史 4 条合格记录的 brand/model 全是 Realme / RMX3888，
而仓库默认写死的是作者自己的 Xiaomi / 25042PN24C —— 直接套用会被判作弊。
"""


class DeviceModel:

    def __init__(self):
        self.brand = "Realme"
        self.model = "RMX3888"
        self.osver = "13"
        self.a_list = "arm64-v8a"


deviceModel = DeviceModel()