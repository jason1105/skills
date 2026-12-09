# C3 试跑样例

以下系统和代码均为虚构。实线从消费方指向契约提供方，虚线表示待确认。

## 需求输入与递归

会员在社区工坊预约工具台，提交预约时检查资格并预占名额。会员可取消和查看自己的预约，工作人员维护开放时段。设计将预约状态、会员资格、开放时段和名额各自交给明确的维护方。

```mermaid
flowchart LR
  subgraph scope["社区工坊预约 · C3 目标草图"]
    query["我的预约查询"]
    booking["预约办理"]
    slots["时段管理"]
    policy["预约资格"]
  end
  query -->|读取我的预约记录| booking
  booking -->|读取开放时段、预占或释放名额| slots
  booking -->|核验预约资格| policy
```

选中 `booking/slots` 下钻。开放日历负责开放计划和容量上限，名额台账负责记录占用和防止超额。预约办理保留在边界外。

```mermaid
flowchart LR
  booking["预约办理"]
  subgraph scope["时段管理 · 组件内部视图 · 目标草图"]
    calendar["开放日历"]
    capacity["名额台账"]
  end
  booking -->|读取开放时段| calendar
  booking -->|预占或释放名额| capacity
  capacity -->|读取时段容量| calendar
```

两条跨界关系合回「预约办理 → 时段管理」，覆盖读取开放时段、预占和释放名额三项操作。需求未细化持久化实现，到此停止。[离线 HTML 样例](workshop-booking-c3.html)与以上两张 Mermaid 图使用相同的模块和依赖。

## 代码输入

输入为虚构工坊的局部实现。

```python
class BookingQuery:
    def __init__(self, records):
        self.records = records

    def mine(self, member_id):
        return self.records.find_by_member(member_id)
```

```mermaid
flowchart LR
  subgraph app["工坊预约查询 · C3 现状草图（局部）"]
    query["我的预约查询"]
    records["预约记录读取接口"]
    query -->|读取会员预约记录| records
  end
```

`BookingQuery.mine` 调用注入对象的 `find_by_member`。代码片段证实读取契约。具体存储实现需继续核对组装代码。

## 描述输入

输入：「社区工坊有会员资格和预约办理。提交预约时会核验资格。工作人员提到通知可能也读预约。」

```mermaid
flowchart LR
  subgraph app["社区工坊 · C3 描述草图（状态待确认）"]
    policy["会员资格"]
    booking["预约办理"]
    notice["预约通知"]
    booking -->|核验预约资格| policy
    notice -.->|待确认：读取预约信息| booking
  end
```

待确认通知读取的是预约记录还是订阅预约事件，以及提供契约的组件。
