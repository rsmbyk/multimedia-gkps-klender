# Data model: custom error pages

`none` — this slice touches no model, migration, endpoint or stored
state. The only new in-memory shape is the handlers' copy pack
(status → heading/lead/`detail`) and the template context
(`error_status`, `error_title`, `error_lead`), both defined in
`multimedia/web/errors.py` and recorded in `contracts/errors.md`.
