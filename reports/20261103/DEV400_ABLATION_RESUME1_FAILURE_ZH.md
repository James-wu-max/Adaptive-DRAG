# DEV400消融：274条授权续跑的故障记录

## Material Passport

- 诊断时间：2026-11-03T18:38:31.172951+08:00。
- 本次只提交NoRet 259条、NoGate 15条，严格限定用户授权的274个方法/题目对。
- 原526条完整记录及原800条首次尝试记录的哈希均未变，方法源码与参考数据未变。
- 仅离线诊断，未增加健康探测模型调用、未更换模型或改提示、未自动开始resume2。

## 本次结果

274条记录均未完成，新增完整题数0；仍为NoRet完整141/400、NoGate完整385/400，总计526完整、274待续。已知原成功请求继续走缓存，没有重跑526条完整记录。

本次8次实际发送中，1次返回已知usage（603 token），5次HTTP 503/InternalServerError，2次AttributeError且usage未知。故障锁拦截267次未发送调用；这些不是267次额外的服务器失败。1次成功模型调用只是失败题中的部分进度，并未完成一整题。

## 供应商状态证据

检查公开官方状态页https://status.deepseek.com/（不带鉴权，不是模型调用）时，页面显示：

> DeepSeek Status Subscribe to updates Switch language Toggle theme Powered by We're experiencing issues DeepSeek V4 Pro API服务(API Service) DeepSeek V4.1 Flash API服务(API Service) 对话服务(Chat Service) DeepSeek 网页/API 部分中断（DeepSeek Web/API Partially Unavailable） 已实施修复，正在监控结果。 A fix has been implemented and the results are being monitored. Monitoring · Ongoing for 1 hour · Affects DeepSeek V4.1 Flash API服务(API Service), 对话服务(Chatservice), and 1 more System status Aug 2026 - Nov 2026 DeepSeek V4 Pro API服务(API Service) 99.70% uptime DeepSeek V4.1 Flash API服务(API Service) 99.52% uptime 搜索API服务(Search API Service) 100.00% uptime 抓取API服务(Fetch API Service) 100.00% uptime 对话服务(Chat Service) 3 components 99.83% uptime 对话服务(Chatservice) 99.54% uptime 上传文件服务(File Upload Service) 100.00% uptime 搜索服务(Search Service) 99.95% uptime Event calendar Nov 2026 M T W T F S S 26 27 28 29 30 31 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 1 2 3 4 5 6 View historical events

该页面公开报告网页/API部分中断、修复后仍在Monitoring；与本次实际收到503相符。公开状态页不能解释每个AttributeError的内部原因，未据此声称已定位或修复SDK错误。

## 成本保留

本次已知费用小计0.00044268元，另7次请求usage未知。两次尝试累计399次实际发送、已知284938 token，已知费用小计0.42638140元，另9次请求usage/费用未知；不能把未知计为零，也不以重试值反填旧请求。费用以账户账单为准，本地检索计算未定价。

两次失败及全部成功缓存均保留。未做不完整子集的EM/F1或Holm比较，不把服务异常当作方法质量结论。

## 后续边界

当前调用均已结束、续跑进程和队列退出码为4。未自动发起下一轮请求。接口恢复后才能考虑再次执行同一未完成范围；本次授权续跑的失败版本单列保留。待续范围与526条只读引用见DEV400_ABLATION_RESUME1_UNFINISHED.json。
