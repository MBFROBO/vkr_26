--- Для БД modula
create view module_action_view as (WITH moudle_conf_action AS (
        SELECT act.id,
        act.category,
        act.description,
        act.documentation_source,
        act.endpoint_url,
        act.handler_type,
        act.label,
        act.method_type,
        act.name,
        conf.module_configuration_id,
        conf.actions_id
        FROM module_action act
            JOIN module_configuration_actions conf ON act.id = conf.actions_id
    )
SELECT mca.id,
mca.category,
mca.description,
mca.endpoint_url,
mca.label,
mca.method_type,
mca.name,
--    mc.description AS module_description,
mca.module_configuration_id AS parentmoduleid


FROM moudle_conf_action mca
    JOIN module_configuration mc ON mc.id = mca.module_configuration_id);