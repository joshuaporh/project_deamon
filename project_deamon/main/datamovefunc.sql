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
			public.cm_daily
					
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

