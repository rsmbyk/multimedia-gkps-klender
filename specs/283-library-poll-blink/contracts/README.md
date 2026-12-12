# Contracts: none

No HTTP endpoint, model, companion route or event payload changes. The `media:status`
event keeps its exact shape (`{online, transfers, files}`); the Media Library listener
simply declines to redraw when the two payloads it consumes are unchanged. The handoff's
poll cadence and dispatch are untouched, so the transfer rail and service-media views —
the event's other consumers — behave exactly as before.
