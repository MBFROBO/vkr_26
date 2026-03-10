--- Для базы данных modula
create view modulea_trigger_view as (

WITH module_conf_trigger AS (
         SELECT trig.id,
            trig.category,
            trig.description,
            trig.handler_type,
            trig.label,
            trig.name,
            trig.type,
            trig.webhook_subscribe_url,
            trig.webhook_unsubscribe_url,
            conf.module_configuration_id,
            conf.triggers_id
           FROM module_trigger trig
             JOIN module_configuration_triggers conf ON trig.id = conf.triggers_id
), module_trigger_description as (SELECT mct.id as id,
    mct.category as category,
    mct.description as description,
    mct.label as label,
    mct.name as name,
    mct.module_configuration_id AS parentmoduleid

   FROM module_conf_trigger mct
     JOIN module_configuration mc ON mc.id = mct.module_configuration_id
), module_inpupt_pid as (
    select * from module_trigger_description mtd join module_trigger_input_parameters mtip on mtd.id = mtip.module_trigger_id 
), mpdule_triggers_all as (
	select * from module_inpupt_pid mip join input_parameter ip on mip.input_parameters_id = ip.id 
)

     
select * from mpdule_triggers_all );