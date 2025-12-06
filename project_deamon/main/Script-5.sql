SELECT traddt, bizdt, sgmt, src, fininstrmtp, fininstrmid, isin, tckrsymb, sctysrs, xprydt, fininstrmactlxprydt, strkpric, optntp, fininstrmnm, opnpric, hghpric, lwpric, clspric, lastpric, prvsclsgpric, undrlygpric, sttlmpric, opnintrst, chnginopnintrst, ttltradgvol, ttltrfval, ttlnboftxsexctd, ssnid, newbrdlotqty, rmks, rsvd1, rsvd2, rsvd3, rsvd4
FROM public.fno_data_stage;

create table cm_daily_2 as select * from fno_data where 1=2;

select ctid,ROW_NUMBER() OVER (ORDER BY traddt DESC),traddt from fno_data_stage ;
select * from fno_data_2 ;

select count(1),traddt from fno_data_stage group by traddt;
select count(1),traddt from fno_data_2 group by traddt;

delete from fno_data_stage;


select count(1),traddt from fno_data_stage group by traddt;
select count(1),traddt from fno_data group by traddt  order by traddt desc limit 20  ;


select count(1),traddt from cm_data_Stage group by traddt;
select count(1),traddt from cm_daily_2 group by traddt  order by traddt desc limit 20  ;

select count(1),traddt from cm_daily group by traddt  order by traddt desc limit 20  ;


	update fno_data_stage 
	set
	traddt='2025-06-27' 
where ctid in
(select ctid from fno_data_stage limit between 4 and 6)
;



select datamovefunc('FNO') ;

delete from fno_data where ctid in ( 

select max(ctid)  

--,trade_date ,symbol 

    from fno_data where traddt='2025-06-27'  

    --and symbol='KOTAKBANK' 

       group by traddt,fininstrmid 

     --having ctid=max(ctid) 

     ) 

     ; 

 



select * from cm_data_stage;
		

	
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
