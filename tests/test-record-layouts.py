"""Existing projects keep their layout; upgrades are previewed and undoable. All data is synthetic."""
import csv
import io
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/receive/scripts'))
import workspaces as w
import records as r
d=w.d

SOURCE='conversation:2026-03-01#instruction-1'
EARLIER_PROJECT='# Example\n\n| Field | Value | Source | Date |\n|---|---|---|---|\n| Format version | 3 | setup | 2025-01-01 |\n| Project ID | P1 | setup | 2025-01-01 |\n| Project | Example | setup | 2025-01-01 |\n| Floor area | 1,200 m2 | survey | 2026-01-15 |\n'
# Quoting, CRLF, BOM and the missing last line ending are all deliberate.
EARLIER_TASKS=('﻿ID,Task,Owner,Due date,Status,Created,Source,Notes\r\n'
 'T-058,"Ask, then draw",A,,open,2026-01-01,kickoff,"first\r\nsecond"\r\n'
 'T-059,Plan,B,soon,"Open. Draft sent to the consultant, two comments left",2026-01-02,kickoff,\r\n'
 'T-060,Survey,"C",,waiting on the surveyor,2026-01-03,,\r\n'
 'T-061,Permit,C,,Sent to the city; they may reply in May,2026-01-03,kickoff,\r\n'
 'T-062,Model,A,,done,2026-01-04,kickoff,').encode()
EARLIER_MARKDOWN='# Tasks\n\nKept by hand.\n\n| ID | Task | Status | Source |\n|---|---|---|---|\n| A-9 | Choose A \\| B | open | kickoff |\n| A-10 | Call | done: agreed. earlier: open | kickoff |\n\nText after the table.\n'

def table(content): return list(csv.DictReader(io.StringIO(content.decode('utf-8-sig'),newline='')))

class Layouts(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.base=Path(self.tmp.name).resolve(); self.root=self.base/'earlier'; self.root.mkdir()
        (self.root/'PROJECT.md').write_text(EARLIER_PROJECT); self.tasks=self.root/'TASKS.csv'; self.tasks.write_bytes(EARLIER_TASKS)
        self.data={'project_root':str(self.root),'dry_run':False}
    def tearDown(self): self.tmp.cleanup()
    def files(self): return {p.relative_to(self.root).as_posix():p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
    def refused(self,code,operation,**values):
        before=self.files()
        with self.assertRaises(d.DomainError) as raised: r.dispatch(operation,{**self.data,**values})
        self.assertEqual(raised.exception.code,code); self.assertEqual(before,self.files())
    def fresh(self,**values):
        root=self.base/'fresh'
        w.project_init({'target':str(root),'name':'Fresh','project_id':'P2','kind':'initiative','type':'internal','status':'active','client_code':'INT','client':'Internal','vocabularies':{'phases':['main'],'scopes':['operations'],'originators':['firm']},'dry_run':False,**values})
        return root
    def upgraded(self):
        preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True})
        return r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':preview['source_sha256'],'resolutions':{'T-061':{'status':'waiting','waiting_on':'the city'}}})

    def test_adding_to_an_earlier_list_appends_one_row_and_nothing_else(self):
        row=r.dispatch('tasks.add',{**self.data,'task':{'description':'New action','source':'https://example.com/issues/7'}})['task']
        after=self.tasks.read_bytes()
        self.assertEqual(row['id'],'T-063'); self.assertTrue(after.startswith(EARLIER_TASKS+b'\r\n'))
        self.assertEqual(after[len(EARLIER_TASKS)+2:].count(b'\r\n'),1); self.assertEqual(len(table(after)),6)
        self.assertEqual(set(self.files()),{'PROJECT.md','TASKS.csv'}); self.assertEqual((self.root/'PROJECT.md').read_text(),EARLIER_PROJECT)

    def test_changing_an_earlier_row_replaces_only_that_row(self):
        r.dispatch('tasks.complete',{**self.data,'id':'T-058','date':'2026-03-01'})
        after=self.tasks.read_bytes(); cut=EARLIER_TASKS.index(b'T-059')
        self.assertTrue(after.endswith(EARLIER_TASKS[cut:])); self.assertEqual(table(after)[0]['Status'],'done')
        self.assertEqual(table(after)[0]['Notes'],'first\r\nsecond')

    def test_what_an_earlier_list_cannot_hold_is_refused_and_preserved(self):
        self.refused('upgrade_required','tasks.complete',id='T-059')
        self.refused('upgrade_required','tasks.cancel',id='T-058',reason='Not needed')
        self.refused('upgrade_required','tasks.update',id='T-058',changes={'status':'deferred'})
        self.refused('upgrade_required','tasks.add',task={'description':'Action','source':SOURCE,'notes':'A note'})
        self.refused('missing_column','tasks.add',task={'description':'Action','source':SOURCE,'related':'T-058'})

    def test_standard_list_refuses_the_new_statuses_unchanged(self):
        self.root=self.fresh(); self.data['project_root']=str(self.root)
        row=r.dispatch('tasks.add',{**self.data,'task':{'description':'Action','source':SOURCE}})['task']
        self.refused('upgrade_required','tasks.update',id=row['id'],changes={'status':'waiting','waiting_on':'the surveyor'})
        self.assertEqual(d.Register(self.root/'TASKS.csv').header,d.TASK_FIELDS)

    def test_upgrade_preview_writes_nothing_and_needs_decisions(self):
        before=self.files(); preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True})
        self.assertEqual(before,self.files()); self.assertIn('1.5.4',preview['older_versions'])
        self.assertEqual(preview['needs_decision'],['T-061']); self.assertEqual(preview['already_plain'],2)
        proposed={s['id']:(s['status'],s['waiting_on']) for s in preview['statuses']}
        self.assertEqual(proposed['T-059'],('open','')); self.assertEqual(proposed['T-060'],('waiting','the surveyor'))
        self.refused('needs_decision','tasks.upgrade',expected_sha256=preview['source_sha256'])
        self.refused('conflict','tasks.upgrade',resolutions={'T-061':{'status':'open'}})

    def test_upgrade_gives_every_row_a_clean_status_and_keeps_its_words(self):
        self.upgraded(); old=table(EARLIER_TASKS); new=table(self.tasks.read_bytes())
        self.assertEqual([x['ID'] for x in old],[x['id'] for x in new])
        for was,now in zip(old,new):
            self.assertIn(now['status'],r.EXTENDED_STATUSES); self.assertIn(was['Notes'],now['notes'])
            self.assertEqual((was['Task'],was['Owner'],was['Due date'],was['Created'],was['Source']),(now['description'],now['owner'],now['due'],now['created'],now['source']))
            if r.word(was['Status']) is None: self.assertIn(was['Status'],now['notes'])
        self.assertFalse(r.dispatch('tasks.upgrade',self.data)['changed'])
        row=r.dispatch('tasks.update',{**self.data,'id':'T-060','changes':{'status':'in-progress'}})['task']
        self.assertEqual(row['waiting_on'],'')

    def test_older_status_after_earlier_does_not_change_the_proposal(self):
        self.tasks.write_bytes(b'ID,Task,Owner,Due,Status,Created,Updated,Source\nT1,One,A,,done: sent. earlier: waiting,2026-01-01,2026-01-02,kickoff\nT2,Two,A,,open and blocked,2026-01-01,2026-01-02,kickoff\n')
        preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True})
        self.assertEqual(preview['statuses'][0]['status'],'completed'); self.assertEqual(preview['needs_decision'],['T2'])
        r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':preview['source_sha256'],'resolutions':{'T2':{'status':'blocked'}}})
        self.assertEqual(table(self.tasks.read_bytes())[0]['notes'],'done: sent. earlier: waiting')

    def test_unknown_person_stays_blank_and_reported(self):
        self.tasks.write_bytes(b'ID,Task,Status,Source\nT1,One,waiting: sent on Monday,kickoff\nT2,Two,open,kickoff\n')
        preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True}); sha=preview['source_sha256']
        self.assertEqual(preview['needs_decision'],['T1']); self.refused('needs_decision','tasks.upgrade',expected_sha256=sha)
        self.refused('invalid_input','tasks.upgrade',expected_sha256=sha,resolutions={'T1':{'status':'waiting','waiting_on':'Not recorded'}})
        result=r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':sha,'resolutions':{'T1':{'status':'waiting','waiting_on':''}}})
        self.assertEqual(result['waiting_on_unknown'],['T1']); self.assertEqual(table(self.tasks.read_bytes())[0]['waiting_on'],'')
        self.assertEqual(r.dispatch('tasks.list',self.data)['waiting_on_unknown'],['T1'])
        self.refused('invalid_input','tasks.update',id='T1',changes={'waiting_on':'unknown'})
        self.refused('invalid_input','tasks.update',id='T2',changes={'status':'waiting'})
        r.dispatch('tasks.update',{**self.data,'id':'T1','changes':{'waiting_on':'the surveyor'}})
        self.assertEqual(r.dispatch('tasks.list',self.data)['waiting_on_unknown'],[])

    def markdown(self):
        self.tasks.unlink(); (self.root/'TASKS.md').write_text(EARLIER_MARKDOWN)
        (self.root/'PROJECT.md').write_text(EARLIER_PROJECT+'\nTasks: [TASKS.md](TASKS.md)\n')

    def test_markdown_list_gains_one_row_and_keeps_the_rest(self):
        self.markdown(); row=r.dispatch('tasks.add',{**self.data,'task':{'description':'New','source':SOURCE}})['task']
        self.assertEqual(row['id'],'A-11'); after=(self.root/'TASKS.md').read_text(); added='| A-11 | New | open | '+SOURCE+' |\n'
        self.assertEqual(after.replace(added,''),EARLIER_MARKDOWN); self.assertIn(added+'\nText after',after)
        (self.root/'TASKS.md').write_text(EARLIER_MARKDOWN+'\n| ID | Task | Status | Source |\n|---|---|---|---|\n')
        self.refused('invalid_register','tasks.add',task={'description':'Other','source':SOURCE})

    def test_markdown_upgrade_and_undo_move_the_file_and_its_link(self):
        self.markdown(); before=self.files(); preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True}); self.assertEqual(before,self.files())
        r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':preview['source_sha256']})
        head,rest=EARLIER_MARKDOWN.split('| ID |'); tail=rest[rest.index('\n\n'):]; self.assertEqual(preview['tasks_md'],{'removes':EARLIER_MARKDOWN[len(head):-len(tail)],'adds':r.MOVED})
        self.assertEqual((self.root/'TASKS.md').read_bytes(),(head+r.MOVED+tail).encode()); self.assertIn('[TASKS.csv](TASKS.csv)',(self.root/'PROJECT.md').read_text())
        self.assertEqual(table(self.tasks.read_bytes())[0]['description'],'Choose A | B')
        r.dispatch('tasks.undo-upgrade',self.data); after=self.files()
        self.assertEqual(before,{k:v for k,v in after.items() if not k.startswith('.as-upgrades/')})

    def test_undo_stops_when_the_text_kept_in_tasks_md_was_edited(self):
        self.markdown(); path=self.root/'TASKS.md'
        path.write_bytes(('\ufeff'+EARLIER_MARKDOWN.split('\n\nText after')[0]).replace('\n','\r\n').encode())  # CRLF, BOM, and the table is the last line
        before=self.files(); sha=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True})['source_sha256']
        r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':sha}); kept=path.read_bytes(); moved=self.tasks.read_bytes()
        self.assertEqual(kept,before['TASKS.md'].split(b'| ID |')[0]+r.MOVED.encode())
        def stops(*said):
            files=self.files()
            for dry in (True,False):
                with self.assertRaises(d.DomainError) as raised: r.dispatch('tasks.undo-upgrade',{**self.data,'dry_run':dry})
                self.assertEqual(raised.exception.code,'changed_since_upgrade'); self.assertEqual(files,self.files())
                for text in said: self.assertIn(text,str(raised.exception))
        path.write_bytes(kept.replace(b'Kept by hand.',b'Call before noon.')); stops('- Kept by hand.','+ Call before noon.')
        r.dispatch('tasks.add',{**self.data,'task':{'description':'Later','source':SOURCE}}); stops('Added: A-11','+ Call before noon.')
        path.write_bytes(kept); stops('Added: A-11'); self.tasks.write_bytes(moved)
        path.unlink(); stops('TASKS.md is gone'); path.write_bytes(kept)
        r.dispatch('tasks.undo-upgrade',self.data); self.assertEqual(before,{k:v for k,v in self.files().items() if not k.startswith('.as-upgrades/')})

    def test_entry_id_names_the_id_column_and_person_stays_blank(self):
        path=self.root/'TIME.csv'; before=b'Entry ID,Date,Person,Hours,Description,Sources\nE-018,2026-02-01,Ana,1.25,Drew,kickoff\n'; path.write_bytes(before)
        entry={'date':'2026-03-01','hours':'2','description':'Reviewed','sources':[SOURCE]}
        self.assertEqual(r.dispatch('time.append',{**self.data,'entry':entry})['entry']['id'],'E-019')
        self.assertEqual(path.read_bytes(),before+('E-019,2026-03-01,,2,Reviewed,'+SOURCE+'\n').encode())
        self.refused('missing_column','time.append',entry={**entry,'hours':'1.75','correction':'E-018'})
        path.write_bytes(before.replace(b'Person',b'ID')); self.refused('invalid_register','time.append',entry=entry)  # two ID columns
        path.write_bytes(before.replace(b'Entry ID',b'Entry')); self.refused('invalid_register','time.append',entry=entry)

    def test_earlier_time_list_gains_one_row_or_is_refused(self):
        path=self.root/'TIME.csv'; before=b'ID,Date,Who,Hours,Description,Source\nH-7,last week,A,1.50,Drew,kickoff\n'; path.write_bytes(before)
        entry={'date':'2026-03-01','hours':'2','description':'Reviewed','sources':[SOURCE]}
        self.assertEqual(r.dispatch('time.append',{**self.data,'entry':entry})['entry']['id'],'H-8')
        self.assertEqual(path.read_bytes(),before+('H-8,2026-03-01,,2,Reviewed,'+SOURCE+'\n').encode())
        self.assertFalse(r.dispatch('time.append',{**self.data,'entry':entry})['changed'])
        self.refused('missing_column','time.append',entry={**entry,'correction':'H-7'})
        path.write_bytes(b'ID,Date,Hours\n'); self.refused('invalid_register','time.append',entry=entry)

    def test_undo_restores_exact_bytes_and_never_discards_later_work(self):
        self.upgraded(); self.assertTrue(r.dispatch('tasks.undo-upgrade',self.data)['changed'])
        self.assertEqual(self.tasks.read_bytes(),EARLIER_TASKS)
        self.assertFalse(r.dispatch('tasks.undo-upgrade',self.data)['changed'])
        self.upgraded(); r.dispatch('tasks.add',{**self.data,'task':{'description':'Later','source':SOURCE}})
        self.refused('changed_since_upgrade','tasks.undo-upgrade')

    def test_a_second_upgrade_the_same_day_never_touches_the_first_backup(self):
        saved=lambda: {k:v for k,v in self.files().items() if k.startswith('.as-upgrades/')}
        def again(who):
            preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True})
            result=r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':preview['source_sha256'],'resolutions':{'T-061':{'status':'waiting','waiting_on':who}}})
            self.assertEqual(preview['saved_to'],result['saved_to']); return Path(result['saved_to']).name
        first=again('the city'); r.dispatch('tasks.undo-upgrade',self.data); kept=saved(); self.assertEqual(len(kept),3)
        self.assertIn('undone',kept['.as-upgrades/'+first+'/upgrade.json'].decode())
        for number in range(2,12):  # past -9, where names stop sorting in order
            self.assertEqual(again('person '+str(number)),first+'-'+str(number))
            self.assertEqual(kept,{k:v for k,v in saved().items() if k in kept}); self.assertEqual(len(saved()),len(kept)+3)
            r.dispatch('tasks.undo-upgrade',self.data); self.assertEqual(self.tasks.read_bytes(),EARLIER_TASKS)
            self.assertEqual(kept,{k:v for k,v in saved().items() if k in kept}); kept=saved()
        self.assertFalse(r.dispatch('tasks.undo-upgrade',self.data)['changed']); self.assertEqual(kept,saved())

    def test_undo_uses_the_upgrade_that_made_the_current_list(self):
        self.upgraded(); first=next((self.root/'.as-upgrades').iterdir()); before=(first/'upgrade.json').read_bytes()
        self.tasks.write_bytes(EARLIER_TASKS)  # put back by hand, so the first upgrade has no undone date
        self.upgraded(); result=r.dispatch('tasks.undo-upgrade',self.data)
        self.assertEqual(Path(result['from']).name,first.name+'-2'); self.assertEqual((first/'upgrade.json').read_bytes(),before)
        self.assertEqual(self.tasks.read_bytes(),EARLIER_TASKS)

    def test_upgrade_fills_the_project_only_from_one_clear_identity(self):
        self.tasks.write_bytes(b'ID,Project,Task,Due,Status,Source\nT1,,One,,open,kickoff\nT2,P1,Two,,open,\n')
        preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True}); self.assertEqual(preview['needs_project'],[])
        r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':preview['source_sha256']}); rows=table(self.tasks.read_bytes())
        self.assertEqual([x['project_id'] for x in rows],['P1','P1'])
        for row in rows:  # no other missing cell is filled
            self.assertEqual([row[k] for k in ('owner','due','created','updated','completed','cancelled','related')],['']*7)
        self.assertEqual(rows[1]['source'],'')

    def test_upgrade_asks_when_project_md_gives_two_ids(self):
        self.tasks.write_bytes(b'ID,Task,Status,Source\nT1,One,open,kickoff\n')
        (self.root/'PROJECT.md').write_text(EARLIER_PROJECT+'| Project ID | P9 | letter | 2026-02-01 |\n')
        preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True}); sha=preview['source_sha256']
        self.assertEqual(preview['needs_project'],['T1']); self.refused('needs_decision','tasks.upgrade',expected_sha256=sha)
        self.refused('invalid_input','tasks.upgrade',expected_sha256=sha,resolutions={'T1':{'project_id':'P9'}})
        r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':sha,'resolutions':{'T1':{'project_id':'P1'}}})
        self.assertEqual(table(self.tasks.read_bytes())[0]['project_id'],'P1')

    def test_shared_list_upgrade_asks_which_project_each_task_belongs_to(self):
        studio=self.base/'studio'; w.dispatch('studio.init',{'target':str(studio),'name':'Studio','task_mode':'portfolio','dry_run':False})
        for number in ('1','2'):
            project=studio/('Projects/P'+number)
            w.dispatch('project.init',{'target':str(project),'studio_root':str(studio),'task_mode':'portfolio','name':'Project '+number,'project_id':'S'+number,'kind':'initiative','type':'internal','status':'active','client_code':'INT','client':'Internal','vocabularies':{'phases':['main'],'scopes':['operations'],'originators':['firm']},'dry_run':False})
            w.dispatch('studio.register',{'studio_root':str(studio),'project_root':str(project),'dry_run':False})
        self.root=studio; self.tasks=studio/'TASKS.csv'; self.data={'project_root':str(studio/'Projects/P1'),'studio_root':str(studio),'dry_run':False}
        original=b'ID,Task,Status,Source\nT1,One,open,kickoff\nT2,Two,Waiting on the city,kickoff\n'; self.tasks.write_bytes(original)
        self.refused('invalid_register','tasks.list')
        preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True}); sha=preview['source_sha256']
        self.assertEqual(preview['needs_project'],['T1','T2']); self.assertEqual(preview['needs_decision'],[])
        self.refused('needs_decision','tasks.upgrade',expected_sha256=sha,resolutions={'T1':{'project_id':'S1'}})
        self.refused('invalid_input','tasks.upgrade',expected_sha256=sha,resolutions={'T1':{'project_id':'S1'},'T2':{'project_id':'S3'}})
        r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':sha,'resolutions':{'T1':{'project_id':'S1'},'T2':{'project_id':'S2'}}})
        self.assertEqual([(x['project_id'],x['status'],x['waiting_on']) for x in table(self.tasks.read_bytes())],[('S1','open',''),('S2','waiting','the city')])
        self.assertEqual([x['id'] for x in r.dispatch('tasks.list',self.data)['tasks']],['T1'])
        r.dispatch('tasks.undo-upgrade',self.data); self.assertEqual(self.tasks.read_bytes(),original)

    def test_a_pipe_is_plain_text_in_csv_and_escaped_only_in_markdown(self):
        text='Choose A | B'; new={'description':text,'source':SOURCE}
        self.assertEqual(r.proposal({'status':'Waiting on Ana | Ben'}),('waiting','Ana | Ben',False))
        self.markdown(); row=r.dispatch('tasks.add',{**self.data,'task':{**new,'description':'Pick C | D'}})['task']
        self.assertEqual(row['description'],'Pick C | D'); self.assertIn('| A-11 | Pick C \\| D | open |',(self.root/'TASKS.md').read_text())
        self.assertEqual([x['description'] for x in r.dispatch('tasks.list',self.data)['tasks']],[text,'Call','Pick C | D'])
        preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True}); r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':preview['source_sha256']})
        r.dispatch('tasks.update',{**self.data,'id':'A-9','changes':{'status':'waiting','waiting_on':'Ana | Ben'}})
        row=table(self.tasks.read_bytes())[0]; self.assertEqual((row['description'],row['waiting_on']),(text,'Ana | Ben'))
        self.assertEqual([x['description'] for x in table(self.tasks.read_bytes())],[text,'Call','Pick C | D']); self.assertNotIn(b'\\|',self.tasks.read_bytes())
        self.root=self.fresh(); data={'project_root':str(self.root),'dry_run':False}; r.dispatch('tasks.add',{**data,'task':new})
        r.dispatch('tasks.update',{**data,'id':'T0001','changes':{'description':'Choose B | C'}}); r.dispatch('tasks.cancel',{**data,'id':'T0001','reason':'A | B dropped'})
        row=table((self.root/'TASKS.csv').read_bytes())[0]; self.assertEqual(row['description'],'Choose B | C'); self.assertIn('"reason":"A | B dropped"',row['history'])
        self.data=data; self.refused('invalid_input','time.append',entry={'date':'2026-03-01','hours':'1','description':text,'sources':[SOURCE]})

    def test_extra_columns_survive_an_upgrade(self):
        self.tasks.write_bytes(b'id,description,status,source,Room\nT1,Action,open,kickoff,Lobby\n')
        preview=r.dispatch('tasks.upgrade',{**self.data,'dry_run':True}); r.dispatch('tasks.upgrade',{**self.data,'expected_sha256':preview['source_sha256']})
        self.assertEqual(table(self.tasks.read_bytes())[0]['Room'],'Lobby')
        r.dispatch('tasks.complete',{**self.data,'id':'T1'}); self.assertEqual(table(self.tasks.read_bytes())[0]['Room'],'Lobby')

    def test_new_project_is_light_and_registers_start_on_first_use(self):
        root=self.fresh(); data={'project_root':str(root),'dry_run':False}
        self.assertEqual({p.name for p in root.glob('*.csv')},{'DOCUMENTS.csv','TASKS.csv'})
        self.assertFalse(r.dispatch('time.list',data)['started']); self.assertFalse((root/'TIME.csv').exists())
        r.dispatch('time.append',{**data,'entry':{'date':'2026-03-01','hours':'1','description':'Work','sources':[SOURCE]}})
        self.assertIn('[TIME.csv](TIME.csv)',(root/'PROJECT.md').read_text()); self.assertTrue(d.verify(data)['valid'])
        (root/'TIME.csv').unlink()
        with self.assertRaises(d.DomainError): r.dispatch('time.list',data)  # linked and missing is an error

    def test_correspondence_facts_are_optional_and_replaceable(self):
        root=self.fresh(); text=(root/'PROJECT.md').read_text()
        self.assertNotIn('| Correspondence language |',text); self.assertNotIn('| Our role |',text)
        shutil.rmtree(root)
        root=self.fresh(correspondence_language='Spanish',our_role="Owner's representative"); text=(root/'PROJECT.md').read_text()
        self.assertIn('| Correspondence language | Spanish | project setup |',text); self.assertIn("| Our role | Owner's representative | project setup |",text)
        w.dispatch('project.facts',{'project_root':str(root),'dry_run':False,'field':'Correspondence language','value':'English','source':SOURCE,'date':'2026-03-01'})
        self.assertIn('| Correspondence language | English |',(root/'PROJECT.md').read_text()); self.assertIn('Was: Spanish',(root/'FACTS-HISTORY.md').read_text())

    def test_every_project_is_told_to_ask_before_each_send(self):
        generated=(self.fresh()/'AGENTS.md').read_text(); template=(ROOT/'skills/project/templates/AGENTS.md').read_text()
        rule=next(line[2:] for line in template.splitlines() if line.startswith('- Email and messages:'))
        self.assertIn('Send only after a yes to sending that message',rule); self.assertIn('Correspondence language without being asked',rule); self.assertIn(rule,generated)
        for text in (generated,template): self.assertIn('sending always needs its own yes',text)

    def test_a_kept_tasks_md_is_not_an_unreceived_file(self):
        root=self.fresh(); (root/'TASKS.md').write_text(r.MOVED+'\n'); (root/'docs').mkdir(exist_ok=True); (root/'docs/TASKS.md').write_text('x')
        found=[f['path'] for f in d.verify({'project_root':str(root)})['findings'] if f['code']=='unreceived_file']
        self.assertEqual(found,['docs/TASKS.md'])

    def test_only_delivered_job_files_are_unreceived(self):
        root=self.fresh()
        for name in ('ffe/jobs/a/input-manifest.json','ffe/jobs/a/1/internal/delivery/b.json','ffe/jobs/a/1/delivery/C.pdf','ffe/jobs/b/delivery/D.pdf','survey.pdf'):
            (root/name).parent.mkdir(parents=True,exist_ok=True); (root/name).write_text(name)
        result=d.verify({'project_root':str(root)}); found=[f['path'] for f in result['findings'] if f['code']=='unreceived_file']
        self.assertEqual(sorted(found),['ffe/jobs/a/1/delivery/C.pdf','ffe/jobs/b/delivery/D.pdf','survey.pdf']); self.assertEqual(result['working_files'],2)

    def test_the_simpler_save_is_for_tasks_and_time_only(self):
        read=lambda name:' '.join((ROOT/name).read_text().split()); core=read('docs/workspace-model.md')
        rule=core[core.index('## Saving tasks and time'):core.index('## Boundaries and identity')]
        for text in ('immediately before replacing it','Replace it in one step','remove `.TASKS.csv.earlier`','Everything else keeps the full sequence','every change to PROJECT.md except the one link line','**TIME.csv.** There is no earlier copy','directly after the last line of the list under Project records','Add no blank line','Change nothing else in PROJECT.md','Never add the entry a second time'): self.assertIn(text,rule)
        for name in ('docs/records/tasks.md','docs/records/time.md','docs/host-harness-contract.md','skills/tasklist/SKILL.md','skills/timetracker/SKILL.md'): self.assertIn('#saving-tasks-and-time',read(name))
        for name in ('docs/records/tasks.md','skills/tasklist/SKILL.md'): self.assertNotIn('demonstrably exclusive access',read(name))
        # The stricter rule stays for everything else.
        self.assertIn('does not apply to documents. Use actual preconditions/exclusive access covering all relevant writers',read('docs/records/documents.md'))
        self.assertIn('Every other change to PROJECT.md and every other record keep the rules above',read('docs/host-harness-contract.md')); self.assertIn('exclusive access covers the relevant writers',read('docs/host-harness-contract.md'))
        self.assertIn('#the-first-time-entry',read('skills/timetracker/SKILL.md')); self.assertNotIn('#saving-tasks-and-time',read('docs/records/facts-and-decisions.md'))
        for name in ('docs/records/invoices.md','docs/records/upgrade.md','docs/records/setup.md','skills/invoice/SKILL.md','skills/receive/SKILL.md'): self.assertNotIn('#saving-tasks-and-time',read(name))

    def test_replacing_a_fact_leaves_one_value_and_keeps_the_old_one(self):
        fact={**self.data,'field':'Floor area','value':'1,250 m2','source':'revised survey','date':'2026-03-01','recorded':'2026-03-02'}
        self.assertTrue(w.dispatch('project.facts',fact)['changed']); text=(self.root/'PROJECT.md').read_text()
        self.assertEqual(text.count('| Floor area |'),1); self.assertIn('1,250 m2',text); self.assertNotIn('1,200 m2',text)
        history=(self.root/'FACTS-HISTORY.md').read_text(); self.assertIn('Was: 1,200 m2 (source: survey, dated 2026-01-15)',history)
        self.assertFalse(w.dispatch('project.facts',fact)['changed']); self.assertEqual(history,(self.root/'FACTS-HISTORY.md').read_text())

    def test_fact_replaced_by_a_decision_needs_the_old_value_there(self):
        decision=self.root/'decisions/0004-area.md'; decision.parent.mkdir(); decision.write_text('# 0004\n\nWe chose the larger plan.\n')
        fact={**self.data,'field':'Floor area','value':'1,250 m2','source':'decision 0004','date':'2026-03-01','decision':'decisions/0004-area.md'}
        before=self.files()
        with self.assertRaises(d.DomainError) as raised: w.dispatch('project.facts',fact)
        self.assertEqual(raised.exception.code,'decision_incomplete'); self.assertEqual(before,self.files())
        decision.write_text('# 0004\n\nThe area was 1,200 m2 (survey, 2026-01-15).\n'); w.dispatch('project.facts',fact)
        text=(self.root/'PROJECT.md').read_text(); self.assertIn('1,250 m2',text); self.assertNotIn('1,200 m2',text); self.assertFalse((self.root/'FACTS-HISTORY.md').exists())

    def test_context_reports_an_earlier_project_without_changing_it(self):
        before=self.files(); result=w.dispatch('context.resolve',{'path':str(self.root)})
        self.assertEqual((result['layout'],result['project_id']),('earlier','P1')); self.assertEqual(before,self.files())

if __name__=='__main__': unittest.main()
