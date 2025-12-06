SELECT
  tckrsymb
,traddt
,    COUNT(1) ct
FROM
    fno_data
WHERE
        1 = 1
    AND tckrsymb = 'KEI'
    AND traddt BETWEEN current_date - 20 AND current_date
GROUP BY
tckrsymb,
    traddt
    order by traddt desc;



SELECT
  TRADDT,count(1)
FROM
    cm_daily
    where 1=1
AND traddt BETWEEN current_date - 30 AND current_date
--    and tckrsymb in ('INFY')
    group by TRADDT
    order by TRADDT desc;



select
trade_Date,count(1) ct
 from
 mto_data 
 where
 1=1
 and symbol='INFY'
and trade_date between current_date -30 and current_date
group by trade_Date
order by trade_Date desc;




SELECT
    d3_date,
    tckrsymb,
    cm3_close,
    delper,
    cm_chg,
    sgmt,
    fininstrmactlxprydt,
    d1_date,
    d2_date,
    cmd1_close,
    cmd2_close,
    cmd3_close,
    cop_d2_d1,
    cop_d3_d2,
    dqd1_delpc,
    dqd2_delpc,
    dqd3_delpc,
    coi_d1,
    coi_d2,
    coi_d3,
    tqdq,
    ttltrfvald3,
    ttltrfvalavg
--    RANK()
--    OVER(
--        ORDER BY
--            cm_chg DESC
--    ) ranks
FROM
    (
        SELECT
            cmd1.tckrsymb,
            (
                CASE
                    WHEN fnod1.fininstrmactlxprydt IS NULL THEN
                        'STK'
                    ELSE
                        'STF'
                END
            )                                                                                                                                         sgmt
            ,
            fnod1.fininstrmactlxprydt,
            cmd1.traddt                                                                                                                               
            d1_date,
            cmd2.traddt                                                                                                                               
            d2_date,
            cmd3.traddt                                                                                                                               
            d3_date,
            ( cmd1.clspric - cmd1.opnpric )                                                                                                                
            cmd1_close,
            ( cmd2.clspric - cmd2.opnpric )                                                                                                                
            cmd2_close,
            ( cmd3.clspric - cmd3.opnpric )                                                                                                                
            cmd3_close,
            ( cmd2.clspric - cmd1.clspric )                                                                                                               
            cop_d2_d1,
            ( cmd3.clspric - cmd2.clspric )                                                                                                               
            cop_d3_d2,
            cmd3.clspric                                                                                                                                cm3_close
            ,
--            round(((((cmd1.clspric - cmd1.opnpric) +(cmd2.clspric - cmd2.opnpric) +(cmd3.clspric - cmd3.opnpric)) / cmd1.clspric) * 100), 3)                           cm_chg
            round(((((cmd1.clspric - cmd1.opnpric) +(cmd2.clspric - cmd2.opnpric) +(cmd3.clspric - cmd3.opnpric))))/3, 3)                           cm_chg
            ,
            round(((dqd1.del_quantt / dqd1.quantity_traded) * 100), 2)                                                                                
            dqd1_delpc,
            round(((dqd2.del_quantt / dqd2.quantity_traded) * 100), 2)                                                                                
            dqd2_delpc,
            round(((dqd3.del_quantt / dqd3.quantity_traded) * 100), 2)                                                                                
            dqd3_delpc,
            round(((dqd1.del_quantt + dqd2.del_quantt + dqd3.del_quantt) /(dqd1.quantity_traded + dqd2.quantity_traded + dqd3.quantity_traded
            )) * 100, 2) delper,
            (
                CASE
                    WHEN fnod1.chnginopnintrst is null THEN
                        0
                    ELSE
                        fnod1.chnginopnintrst
                END
            )                                                                                                                                         
            coi_d1,
            (
                CASE
                    WHEN fnod2.chnginopnintrst IS NULL THEN
                        0
                    ELSE
                        fnod2.chnginopnintrst
                END
            )                                                                                                                                         
            coi_d2,
            (
                CASE
                    WHEN fnod3.chnginopnintrst IS NULL THEN
                        0
                    ELSE
                        fnod3.chnginopnintrst
                END
            )                                                                                                                                         
            coi_d3,
            ( ( cmd1.ttltradgvol + cmd2.ttltradgvol + cmd3.ttltradgvol ) / ( cmd1.ttlnboftxsexctd + cmd2.ttlnboftxsexctd + cmd3.ttlnboftxsexctd ) )                     tqdq,
            cmd3.ttltrfval/10000000  ttltrfvald3,
            (
            (((cmd1.ttltrfval + cmd2.ttltrfval + cmd3.ttltrfval )/3)/10000000) 
            )  ttltrfvalavg
        FROM
                 cm_daily cmd1
            JOIN mto_data    dqd1 ON cmd1.tckrsymb = dqd1.symbol
                                  AND cmd1.traddt = dqd1.trade_date
            LEFT JOIN fno_data fnod1 ON cmd1.traddt = fnod1.traddt
                                           AND cmd1.tckrsymb = fnod1.tckrsymb
                                           AND 'STF' = fnod1.fininstrmtp
            JOIN cm_daily cmd2 ON cmd1.tckrsymb = cmd2.tckrsymb
                                     AND cmd1.sctysrs = cmd2.sctysrs
            JOIN mto_data    dqd2 ON cmd2.tckrsymb = dqd2.symbol
                                  AND cmd2.traddt = dqd2.trade_date
            LEFT JOIN fno_data fnod2 ON cmd2.traddt = fnod2.traddt
                                            and cmd2.tckrsymb = fnod2.tckrsymb
                                           AND 'STF' = fnod2.fininstrmtp
                                           AND fnod2.fininstrmactlxprydt = fnod1.fininstrmactlxprydt
              JOIN cm_daily cmd3 ON cmd1.tckrsymb = cmd3.tckrsymb
                                     AND cmd1.sctysrs = cmd3.sctysrs
            JOIN mto_data    dqd3 ON cmd3.tckrsymb = dqd3.symbol
                                  AND cmd3.traddt = dqd3.trade_date
            LEFT JOIN fno_data fnod3 ON cmd3.traddt = fnod3.traddt
                                           AND cmd3.tckrsymb = fnod3.tckrsymb
                                           AND 'STF' = fnod3.fininstrmtp
                                           AND fnod3.fininstrmactlxprydt = fnod1.fininstrmactlxprydt
        WHERE
                1 = 1
            AND cmd1.sctysrs = 'EQ'
            AND cmd1.traddt = TO_DATE('2025-11-17', 'YYYY-MM-DD')     --p.d1                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       1', 'YYYY-MM-DD' )--p.d1
            AND cmd2.traddt = TO_DATE('2025-11-18', 'YYYY-MM-DD')--p.d2
            AND cmd3.traddt = TO_DATE('2025-11-19', 'YYYY-MM-DD')--p.d3
            AND 1 = (
                CASE
                    WHEN fnod1.fininstrmactlxprydt IS NULL THEN
                        1
--                    WHEN fnod1.fininstrmactlxprydt = TO_DATE('2025-11-27', 'YYYY-MM-DD') THEN
                    WHEN fnod1.fininstrmactlxprydt = TO_DATE('2025-12-24', 'YYYY-MM-DD') THEN
                        1
                    ELSE
                        2
                END
            )
    )  swingrs
WHERE
        1 = 1
--        and tckrsymb in ('UBL','DIVISLAB','CROMPTON','GODREJCP')
--and (cmd1_close + cmd2_close + cmd3_close) >0
and 1= (case when sgmt ='STF'  AND ( cop_d2_d1 > 0   and cop_d3_d2 > 0 ) and (coi_d1 + coi_d2 + coi_d3) > 0  then 1
         when   sgmt ='STK' AND ( cop_d2_d1 > 0   and cop_d3_d2 > 0 ) then 1
         else 2
         end)
         and  delper >35
--and ((ttltrfvald3>ttltrfvalavg) and ttltrfvalavg>75) and cm_chg between 0 and 5  and tqdq between 40 and 500
         and sgmt in ('STF','STK')
--        and   sgmt = 'STK'  
        and ((ttltrfvald3>ttltrfvalavg) and ttltrfvalavg>75)
--        and tckrsymb  like '%ETF%'

--    order
--    by
--   tqdq
--    cm_chg
--    desc
--                     limit     20
;
    
    
    
    
    create or replace
function datamovefunc(var text)
returns text  
language plpgsql
as
$$
declare
returnStatus text;

text_var1 text;

text_var2 text;

text_var3 text;

begin
	text_var1 := null;

text_var2 := null;

text_var3 := null;

if var = 'CM' then 	
	begin	
				insert
			into
			public.cm_daily_2
					
					select  
					
					to_date(substr(traddt, 1, 10), 'yyyy-mm-dd') traddt,  
					
					to_date(substr(bizdt, 1, 10), 'yyyy-mm-dd') bizdt,
			sgmt,
			src,
			fininstrmtp,
			fininstrmid,
			isin,
			tckrsymb,
			sctysrs, 					
				NULL xprydt, 
					
					NULL fininstrmactlxprydt,
			null strkpric,
			null 	optntp,
			fininstrmnm,
			opnpric,
			hghpric,
			lwpric,
			clspric,
			lastpric,
			prvsclsgpric,
			null 	undrlygpric,
			sttlmpric,
			null 	opnintrst,
			null 	chnginopnintrst,
			ttltradgvol,
			ttltrfval,
			ttlnboftxsexctd,
			ssnid,
			newbrdlotqty,
			null 	rmks,
			null 	rsvd1,
			null 	rsvd2,
			null 	rsvd3,
			null 	rsvd4
		from
			public.cm_data_stage ;

		
returnStatus := 'OK';
	exception
		when others then 
			rollback;
			
			get STACKED diagnostics text_var1 = MESSAGE_TEXT,
			                      text_var2 = PG_EXCEPTION_DETAIL,
			                      text_var3 = PG_EXCEPTION_HINT;
			
			returnStatus := 'Return value is: v1 %  v2 %  v3 %',
			text_var1 ,
			text_var2,
			text_var3;
			
			raise notice 'Return value is: v1 %  v2 %  v3 %',
			text_var1 ,
			text_var2,
			text_var3;
		end ;
elsif var = 'FNO' then
	 	 
	begin
					insert
			into
			public.fno_data			
					select  
			to_date(substr(traddt, 1, 10), 'yyyy-mm-dd') traddt,  
			to_date(substr(bizdt, 1, 10), 'yyyy-mm-dd') bizdt,
			sgmt,
			src,
			fininstrmtp,
			fininstrmid,
			isin,
			tckrsymb,
			sctysrs, 
			to_date(substr(xprydt, 1, 10), 'yyyy-mm-dd') xprydt,	
			to_date(fininstrmactlxprydt, 'yyyy-mm-dd') fininstrmactlxprydt,
			strkpric,
			optntp,
			fininstrmnm,
			opnpric,
			hghpric,
			lwpric,
			clspric,
			lastpric,
			prvsclsgpric,
			undrlygpric,
			sttlmpric,
			opnintrst,
			chnginopnintrst,
			ttltradgvol,
			ttltrfval,
			ttlnboftxsexctd,
			ssnid,
			newbrdlotqty,
			rmks,
			rsvd1,
			rsvd2,
			rsvd3,
			rsvd4
		from
			public.fno_data_stage ;
		
--		commit;
		
		returnStatus := 'OK';

exception
when others
then 
		rollback;
	
	get STACKED diagnostics text_var1 = MESSAGE_TEXT,
	                      text_var2 = PG_EXCEPTION_DETAIL,
	                      text_var3 = PG_EXCEPTION_HINT;
	
	returnStatus := 'Return value is: v1 %  v2 %  v3 %',
	text_var1 ,
	text_var2,
	text_var3;
	
	raise notice 'Return value is: v1 %  v2 %  v3 %',
	text_var1 ,
	text_var2,
	text_var3;
end;
elsif var = 'MTO' then 
	 	returnStatus := 'OK';
else
	 	returnStatus := 'NONE';
end if;

return returnStatus;
end;

$$;

select datamovefunc('FNO') ;
;

DO $$
declare
returnmsg text;
   text_var1 text;
   text_var2 text;
   text_var3 text;
begin
RAISE NOTICE 'Inserting data';
	insert into testing (col_number) values ('a');
	commit;
exception
when others then 
GET STACKED DIAGNOSTICS text_var1 = MESSAGE_TEXT,
                      text_var2 = PG_EXCEPTION_DETAIL,
                      text_var3 = PG_EXCEPTION_HINT;
 RAISE NOTICE 'Return value is: v1 %  v2 %  v3 %',text_var1 , text_var2, text_var3;
end $$;

