# -*- coding: utf-8 -*-
from utils import draw
column = '碳储量（万t)'
# draw(column=column)#绿色
url = 'https://geo.datav.aliyun.com/areas_v3/bound/geojson?code=610000_full'

#灰色渐变
# draw(column="净碳排放量（万t）",colors = [(0.5, 0.5, 0.5, 0.25), (0.5, 0.5, 0.5, 0.5), (0.5, 0.5, 0.5, 0.75), (0.5, 0.5, 0.5, 1)],thresholds=[0,500,1000,5000,10000])

#灰色渐变
# draw(column="碳补偿资金 Mi（万元）",colors = [(0.5, 0.5, 0.5, 0.2), (0.5, 0.5, 0.5, 0.4), (0.5, 0.5, 0.5, 0.6),(0.5, 0.5, 0.5, 0.8), (0.5, 0.5, 0.5, 1)],thresholds=[-100000,-50000,-20000,0,50000,250000])

draw(column="碳补偿资金 Mi（万元）",# 更深的黄色和粉红色
colors = [(238/255,245/255,175/255,1), (232/255, 165/255, 209/255,1)],thresholds=[-100000,0,250000],labels = ["支付区","获补区"],title="碳补偿分布")