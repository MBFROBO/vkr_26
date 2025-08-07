CREATE OR REPLACE VIEW actions_views as ( SELECT a.id,
    a.embedding,
    a.category,
    a.description,
    a.endpoint_url,
    a.label,
    a.method_type,
    a.name,
    a.module_description,
    a.module_label,
    a.module_name,
    m.rest_api_base_url,
    m.webhook_base_url,
    m.icon_path,
    m.theme
   FROM actions a
     JOIN modules m ON a.module_name::text = m.name::text;)