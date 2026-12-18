# Network description: the standard form

One file per network, copied from `networks/template.json`. Check it with

    python3 -m netsim.exp.network networks/<name>.json

Every field is either given or left open (`null`). A given field is what the testbed is built to.
An open field takes the testbed's default and becomes something an experiment can sweep; the
checker lists the open fields and which difficulty dimension each one affects.

## 1. Structure
- `kind`: the type of network in a few words.
- `roles`: each device role with a rough count, and whether the testbed runs it (`emulated`) or only records it.
- `sites`, `customers`: how many, and how devices are spread over them (even, or a few large ones).
- `connectivity`: how roles connect: rings, hubs, dual attachment, single attachment.

## 2. Ownership boundary
- `managed_roles`: what the operator manages.
- `unmanaged`: equipment that carries the operator's traffic but is not theirs (customer switches,
  carrier lines, third-party devices): what, where it sits, and in which tools it appears, if any.

## 3. Design
- `routing`: the protocols in use and their roles.
- `services`: what customers buy and how it is built.
- `redundancy`: where there are two of something, and how failover works.

## 4. Tools
One entry per system the agent can query. Each entry says what the system is and exactly how it is reached:

- `name`, `product`: which system, and which product or API shape.
- `backing`: the real product, or a stand-in inside the tool server.
- `endpoint`, `auth`: where the real product listens and how to authenticate, if it is one.
- `mcp_tools`: the exact tool names the agent sees for this system. The checker compares them with what the tool server offers.
- `knows`, `does_not_know`: what the system can and cannot tell.
- `naming`: how it names devices and ports.
- `staleness`: how out of date it can be.
- `time_behaviour`: whether its answers are cut off at ticket time.
- `setting_applied_to`: where an experiment changes what the agent sees: the data behind a real product, or the answers of a stand-in.
- `external_agent`: whether an agent's own connector for this system can be pointed at it.
- `limits`: paging, denied commands, timeouts, retention.

## 4b. Access
How an agent connects as a whole: `protocol`, `start_command`, `tool_profile`, `remote_access`,
`auth`, `session_isolation`, `call_logging`, and how the ticket goes in (`ticket_in`) and the answer
comes out (`answer_out`).

## 5. Normal background
What a quiet day looks like: `alarms_opened_per_day`, `open_problems`, `chronic_flappers`,
`share_down_normally`, `log_lines_per_day`, `history_available`.

## 6. Scale
`devices_on_record`, `interfaces_on_record`, and which part the testbed emulates (`part_emulated`).
