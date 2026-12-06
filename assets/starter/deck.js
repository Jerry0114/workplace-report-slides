window.REPORT_DECK = {
  "report": {
    "lang": "zh-CN",
    "title": "客户线上开通提效与自动审核专项汇报",
    "organization": "项目负责人汇报范本",
    "footer": "客户线上开通流程优化与自动审核专项汇报"
  },
  "slides": [
    {
      "id": "cover",
      "kind": "cover",
      "kicker": "项目负责人阶段复盘",
      "title": "客户线上开通提效与自动审核专项汇报",
      "titleLines": [
        "客户线上开通提效",
        "与自动审核专项汇报"
      ],
      "lead": "6 步简 3 步已上线见效，自动审核 10% 试运行待拍板",
      "meta": "汇报人：项目负责人 · 客户体验与流程优化专项组 ｜ 8 分钟复盘与资源拍板"
    },
    {
      "id": "agenda",
      "kind": "agenda",
      "title": "目录",
      "kicker": "CONTENTS",
      "lead": "先讲已上线结果与试运行拍板，再拆解团队协作与 Q1 推进安排。",
      "items": [
        {
          "number": "01",
          "label": "业务结果与趋势",
          "text": "完成率 45% 升至 68%，繁琐类客诉环比降 40%"
        },
        {
          "number": "02",
          "label": "改版方案与对比",
          "text": "6 步合并 3 步并删 8 个字段，10 月初零 P0 上线"
        },
        {
          "number": "03",
          "label": "试运行与拍板",
          "text": "自动审核已跑通 10% 试点，对照节前 30% 与节后全量方案"
        },
        {
          "number": "04",
          "label": "协作与下季规划",
          "text": "专职测试排期瓶颈与补位诉求，明年 Q1 续费提醒计划边界"
        }
      ]
    },
    {
      "id": "part-1",
      "kind": "section",
      "kicker": "PART 01",
      "title": "对事：业务结果与方案验证",
      "lead": "先核验已上线的实绩数据，再区分 10% 试运行与未动工计划"
    },
    {
      "id": "kpi-summary",
      "kind": "summary",
      "title": "三步简化首月见效，开通完成率提升 23 个百分点",
      "statusBanner": {
        "type": "info",
        "pill": "口径边界",
        "text": "完成率与客诉均为 10 月流程简版上线后的真实运行结果；自动审核仅占 10% 试点，尚未计入全量收益。"
      },
      "items": [
        {
          "statusLabel": "已上线见效",
          "statusType": "done",
          "value": "68%",
          "label": "11 月线上开通完成率",
          "text": "较改版前 45% 提升 +23 pct；10 月初上线至今保持零 P0 事故。"
        },
        {
          "statusLabel": "已上线见效",
          "statusType": "done",
          "value": "-40%",
          "label": "“太繁琐”客服投诉量",
          "text": "11 月统计环比显著回落，前端表单减负直接减少客服催办进线。"
        },
        {
          "statusLabel": "试运行 · 待拍板",
          "statusType": "pilot",
          "value": "10%",
          "label": "自动审核试点订单占比",
          "text": "11 月底完工并开始小流量灰度验证，是否扩至 30% 需今日拍板。"
        }
      ],
      "actionBar": {
        "label": "本场汇报目标",
        "text": "请管理层选定自动审核放量节奏（建议节前扩至 30%），并确认明年 Q1 补充 1 名专职测试。"
      }
    },
    {
      "id": "trend-chart",
      "kind": "chart",
      "title": "8–11 月开通完成率逐月攀升，10 月初上线成为拐点",
      "chartTitle": "月度线上开通完成率走势（%）",
      "barLegend": "完成率",
      "lineLegend": "提升趋势",
      "maxValue": 80,
      "milestoneIndex": 2,
      "milestoneLabel": "10 月初 3 步版上线",
      "bars": [
        { "label": "8 月（6 步）", "value": 45 },
        { "label": "9 月（改版）", "value": 47 },
        { "label": "10 月（上线）", "value": 61, "active": true },
        { "label": "11 月（实绩）", "value": 68, "highlight": true }
      ],
      "insightTitle": "走势复盘结论",
      "insights": [
        {
          "label": "上线即产生跃升",
          "text": "10 月初 3 步版上线当月完成率跳升 14 pct，11 月稳步站上 68%。"
        },
        {
          "label": "客服进线同步减压",
          "text": "中途流失明显收窄，11 月“太繁琐”类投诉较改版前环比下降 40%。"
        },
        {
          "label": "严格隔离试点收益",
          "text": "以上成果均来自流程减负，10% 自动审核仅小流量验证，不混算为全量收益。"
        }
      ]
    },
    {
      "id": "before-after-case",
      "kind": "case",
      "title": "6 步合并为 3 步并删减 8 个冗余字段，直击中途流失",
      "problem": {
        "badge": "改版前卡点",
        "heading": "流程过长拖垮转化",
        "points": [
          {
            "label": "原有 6 步跨度太散",
            "text": "55% 客户填写到一半放弃，8 月完成率长期停在 45%。"
          },
          {
            "label": "8 个非必填字段干扰",
            "text": "与开户主流程无关，拉长单次填写时间并推高退回率。"
          },
          {
            "label": "客服频繁被催办进度",
            "text": "前端体验卡壳直接转为人工客服重复解释工作量。"
          }
        ]
      },
      "middleHeading": "关键改版动作（9 月交付 · 10 月初上线）",
      "actions": [
        {
          "label": "6 步合并为 3 步极简链路",
          "text": "将身份核验、信息录入与确认提交合并为三段清晰页面，去掉来回跳转等待。"
        },
        {
          "label": "果断砍掉 8 个非必填字段",
          "text": "仅保留合规与审核必需项，低频补充资料后置或自动复用已有档案信息。"
        },
        {
          "label": "前置交互走查 · 零 P0 上线",
          "text": "上线前由设计、产品与研发联合走查所有异常分支，10 月初平稳发布未出严重故障。"
        }
      ],
      "results": {
        "badge": "已上线见效",
        "heading": "改版后真实收益",
        "stats": [
          { "value": "45% → 68%", "label": "线上开通完成率（+23 pct）" },
          { "value": "-40%", "label": "“太繁琐”客服投诉环比下降" }
        ],
        "note": "先砍冗余步骤，再稳上线验证。"
      }
    },
    {
      "id": "pilot-decision",
      "kind": "comparison",
      "title": "自动审核 10% 试点跑通，建议节前扩至 30% 控制风险",
      "statusBanner": {
        "type": "pilot",
        "pill": "开发完成 · 10% 试运行 · 待拍板",
        "text": "11 月底已完成编码，当前仅覆盖 10% 订单，尚未全国放量。"
      },
      "items": [
        {
          "recommended": true,
          "badge": "方案 A 推荐",
          "label": "节前扩至 30% 灰度放量",
          "rows": [
            { "key": "核心收益", "text": "用中等流量验证规则边界，可控消化特殊单据，避免春节前后出现系统卡堵。" },
            { "key": "主要代价", "text": "全国全量见效比方案 B 延后约 3 周，需测试额外执行两轮规则回归校验。" },
            { "key": "即刻动作", "tone": "done", "text": "拍板后本周锁定 30% 灰度白名单。" }
          ]
        },
        {
          "recommended": false,
          "badge": "方案 B 备选",
          "label": "节后一次性全国放开",
          "rows": [
            { "key": "主要收益", "text": "只做一次配置切换，全部门同日切换，宣传与客服口径无需分阶段更新。" },
            { "key": "潜在风险", "tone": "risk", "text": "10% 跳 100% 跨度过大，规则误拦截或峰值超时将瞬间引发大面积客服积压。" },
            { "key": "前置条件", "text": "需临时抽调人工兜底，且目前测试排期明显不足。" }
          ]
        }
      ],
      "actionBar": {
        "label": "建议管理层拍板",
        "text": "批准方案 A，以“节前 30% 灰度达标 → 节后稳步全国放量”节奏推进，兼顾安全与速度。"
      }
    },
    {
      "id": "team-people",
      "kind": "dual",
      "title": "对人盘点：产品研发协同顺畅，测试人力是放量核心瓶颈",
      "teamPanel": {
        "heading": "跨职能协作运行状态（对人专页）",
        "members": [
          {
            "role": "产品 & 交互设计",
            "statusLabel": "协作顺畅",
            "statusType": "done",
            "detail": "设计稿提前走查，开发阶段返工明显减少"
          },
          {
            "role": "前端 & 后端研发",
            "statusLabel": "交付稳定",
            "statusType": "done",
            "detail": "10 月零 P0 落地，11 月底如期交出自动审核"
          },
          {
            "role": "专职测试（QA）",
            "statusLabel": "满载瓶颈",
            "statusType": "risk",
            "detail": "既保老流程回归又要测自动审核，排队严重"
          },
          {
            "role": "客服 & 业务运营",
            "statusLabel": "配合到位",
            "statusType": "done",
            "detail": "按周归集客户投诉标签，支撑上线验证判断"
          }
        ]
      },
      "highlights": [
        {
          "label": "做得顺的地方：前置走查大幅降返工",
          "text": "产品与研发接口明确，设计阶段即完成异常分支确认，上线节奏稳定，跨组沟通耗时较往期下降。"
        },
        {
          "tone": "risk",
          "label": "卡壳的地方：测试人力卡住扩量节奏",
          "text": "自动审核涉及规则分支与老版本兼容性回归，目前单人测试承压，已成为扩至 30% 及 Q1 新需求的明确瓶颈。"
        }
      ],
      "resourceAsk": {
        "badge": "明确资源诉求",
        "title": "申请明年 Q1 为专项组补充 1 名专职测试",
        "detail": "同步保障自动审核全国放量压测与 Q1 新需求顺利启动"
      }
    },
    {
      "id": "roadmap-q1",
      "kind": "roadmap",
      "title": "四阶段推进路线：先稳放量，Q1 再启老客户续费提醒",
      "steps": [
        {
          "phase": "12 月中",
          "statusLabel": "待本次拍板",
          "statusType": "pilot",
          "label": "节前扩至 30% 灰度",
          "text": "按方案 A 放开 30% 订单白名单，监测异常单拦截准确率与人工转审时效。"
        },
        {
          "phase": "明年 1 月",
          "statusLabel": "资源补位",
          "statusType": "risk",
          "label": "补充 1 名专职测试",
          "text": "补齐测试排期卡口，完成全分支回归用例沉淀与高并发压测，托底全量发布。"
        },
        {
          "phase": "明年 2 月",
          "statusLabel": "灰度后推进",
          "statusType": "primary",
          "label": "自动审核全国放量",
          "text": "当 30% 灰度指标达标且人力补位到位后，分批切换全国自动审核全量覆盖。"
        },
        {
          "phase": "明年 3 月",
          "statusLabel": "计划中 · 未动工",
          "statusType": "planned",
          "label": "老客户续费提醒立项",
          "text": "12 月初会后定下 Q1 计划，目前尚未动工，待自动审核稳态运行后启动需求评审。"
        }
      ],
      "takeawayLabel": "状态严格区分：",
      "takeaway": "3 步简化已于 10 月上线见效；自动审核目前仅 10% 试运行待拍板；「老客户到期续费提醒」为明年 Q1 计划，当前尚未动工。"
    },
    {
      "id": "closing",
      "kind": "closing",
      "title": "聚焦结果，稳步推进",
      "lead": "确认 30% 灰度放量方案与 Q1 测试补位后，专项组即刻进入下一阶段执行",
      "meta": "感谢审阅与指导 · 欢迎现场质询与拍板 ｜ 客户体验与流程优化专项组"
    }
  ]
};
