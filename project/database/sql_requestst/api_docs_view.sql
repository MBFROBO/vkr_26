CREATE OR REPLACE VIEW api_docs_view as ( SELECT ad.id,
    ad.source_url,
    ad.content,
    ad.embedding,
    ad.chunk_id,
    ad.created_at,
    m.name AS module_name,
    m.label AS module_label,
    m.description AS module_description,
    m.rest_api_base_url,
    m.webhook_base_url,
    m.id AS module_id
   FROM api_docs ad
     JOIN modules m ON ad.module_id = m.id;)