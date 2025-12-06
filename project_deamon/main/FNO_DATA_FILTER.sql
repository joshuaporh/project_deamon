select 
* 
from cm_daily cm1
where 1=1
and cm1.tckrsymb ='TATACONSUM'
order by CM1.TRADDT DESC
limit  10;


select * from fno_data f1 order by traddt desc;

select current_Date;

create table nifty50_scrip  (name text, sector text, symbol text, const_per numeric, start_date date default current_date, end_date date default null);

select * from nifty50_scrip;
select distinct undrlygpric  from fno_data where tckrsymb like 'NIFTY' 
--order by traddt 
and traddt =to_date('2025-07-18','yyyy-mm-dd')
and fininstrmtp ='IDF'
limit 50; 
-- calcualte n50 price

select * 

--traddt,symbol,tradedt,clspric,const_per,pricecontri,undrlygpric
select * from 
( select 
*
--tradedt 
--,sum(n50cm.pricecontri) n50sum
--,n50cm.pricecontri
from 
(
-- data from
select n50Dat.symbol ,cmd.traddt tradedt
, cmd.clspric clspric
, n50Dat.const_per
, ((cmd.clspric*n50Dat.const_per)) priceContri
from nifty50_scrip n50Dat -- base scrip
left outer join  cm_daily cmd -- cm data
on n50dat.symbol=cmd.tckrsymb
and cmd.traddt =to_date('2025-07-18','yyyy-mm-dd')
) n50cm
--group by tradedt
--join (select distinct undrlygpric,traddt  from fno_data where tckrsymb like 'NIFTY' 
----order by traddt 
--and traddt =to_date('2025-07-18','yyyy-mm-dd')) n50price
--on n50cm.tradedt = n50price.traddt 
) n50res
;

-- get nifty futures
-- get the option chain for date of expiry
-- get +20 days ahead data
-- 

/*
ininstrmnm, optntp
*/

select distinct  fininstrmtp from fno_data limit 10;
select 
traddt,tckrsymb,undrlygpric
from fno_data where
1=1
and traddt between to_date('2025-01-01','yyyy-mm-dd') and to_date('2025-09-30','yyyy-mm-dd')
--and fininstrmactlxprydt='2025-07-24'
--and fininstrmtp ='IDF' 
--limit 50
and tckrsymb='NIFTY'
and fininstrmtp ='IDF'
group by 
traddt,tckrsymb,undrlygpric
order by traddt asc
;


/*
 Futures 
  
 */
select 
traddt,tckrsymb,xprydt,fininstrmactlxprydt,strkpric,optntp,fininstrmnm,opnpric,hghpric,lwpric,clspric,lastpric,prvsclsgpric,sttlmpric,opnintrst,chnginopnintrst,ttltradgvol,ttltrfval,ttlnboftxsexctd,newbrdlotqty,undrlygpric
from fno_data where
1=1
and traddt between  to_date('2025-01-01','yyyy-mm-dd') and to_date('2025-09-30','yyyy-mm-dd')
and tckrsymb='NIFTY'
and fininstrmtp ='IDF'
order by traddt,fininstrmactlxprydt,fininstrmnm  asc
; 


/*
 * options
 */

select 
traddt,tckrsymb,xprydt,fininstrmactlxprydt,strkpric,optntp,fininstrmnm,opnpric,hghpric,lwpric,clspric,lastpric,prvsclsgpric,sttlmpric,opnintrst,chnginopnintrst,ttltradgvol,ttltrfval,ttlnboftxsexctd,newbrdlotqty,undrlygpric
from fno_data where
1=1
--and tckrsymb like 'NIFTY' 
--order by traddt 
and traddt between  to_date('2025-07-01','yyyy-mm-dd') and to_date('2025-09-31','yyyy-mm-dd')
--and fininstrmactlxprydt='2025-07-24'
and fininstrmactlxprydt between 
and strkpric between undrlygpric-2000 and undrlygpric+2000
--and fininstrmtp ='IDF' 
--limit 50
and tckrsymb='NIFTY'
and fininstrmtp ='IDO'
and (strkpric%100)=0
order by traddt,fininstrmactlxprydt,strkpric,optntp  asc
; 

select (24600%100);

