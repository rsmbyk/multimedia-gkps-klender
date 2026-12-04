# Contracts

none — no external interface changes. The `POST /tatib/<service_id>/copy-as-template/` endpoint keeps its existing request/response shape (`{"name": ...}` optional JSON body; 201 with `{id,url}` on success; 400 on invalid name; 403/405/409 as before).
