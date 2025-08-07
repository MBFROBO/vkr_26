CREATE OR REPLACE VIEW triggers_view as (SELECT t.id,
    t.embedding,
    t.category,
    t.description,
    t.label,
    t.name,
    t.module_description,
    t.module_label,
    t.module_name,
    m.rest_api_base_url,
    m.webhook_base_url,
    m.icon_path,
    m.theme
   FROM triggers t
     JOIN modules m ON t.module_name::text = m.name::text;)