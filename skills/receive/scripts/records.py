#!/usr/bin/env python3
"""CSV record owners. Nothing is converted or inferred, except a task upgrade the caller has accepted.
"""
import csv
import difflib
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import sys

# Import shared code by exact packaged path AND bytes; persistent hosts must not
# reuse a sibling from another installed release through sys.modules['documents'].
import importlib.util
import hashlib
_module_path=Path(__file__).with_name('documents.py')
_module_key='_as_documents_'+hashlib.sha256(str(_module_path.resolve()).encode()+_module_path.read_bytes()).hexdigest()
if _module_key not in sys.modules:
    _spec=importlib.util.spec_from_file_location(_module_key,_module_path)
    _module=importlib.util.module_from_spec(_spec); sys.modules[_module_key]=_module; _spec.loader.exec_module(_module)
d=sys.modules[_module_key]

def number(value,positive=False):
    try: n=Decimal(str(value))
    except InvalidOperation: d.fail('invalid_number','explicit finite decimal required')
    if not n.is_finite() or (positive and n<=0): d.fail('invalid_number','explicit positive finite decimal required')
    return n

STATUSES=('open','in-progress','blocked','completed','cancelled')
EXTENDED_STATUSES=(*STATUSES,'waiting','deferred')
STATUS_WORDS={'open':'open','todo':'open','to do':'open','in progress':'in-progress','blocked':'blocked','waiting':'waiting','deferred':'deferred','completed':'completed','complete':'completed','done':'completed','closed':'completed','cancelled':'cancelled','canceled':'cancelled'}
STATUS_PATTERN=re.compile(r'\b(?:'+'|'.join(re.escape(w).replace(r'\ ',r'[\s_-]+') for w in sorted(STATUS_WORDS,key=len,reverse=True))+r')\b',re.I)
ALIASES={'description':{'description','task','action'},'due':{'due','due date'},'project_id':{'project id','project'}}
TIME_ALIASES={'id':{'id','entry id'},'sources':{'sources','source'}}
MOVED='The task list is now in [TASKS.csv](TASKS.csv).'  # takes the place of the table in TASKS.md
OLDER_VERSIONS='Arch Studio 1.5.4 and earlier, and hosts that deliver those releases, cannot list, add or change tasks in an upgraded register. Everyone who works on these tasks needs 1.5.5 or later.'

PLACEHOLDERS={'not recorded','unknown','tbd','n/a','none','?'}  # never a person

def plain(value): return re.sub(r'[\s_-]+',' ',value.strip().lower())
def word(value): return STATUS_WORDS.get(plain(value))

def match_columns(header,fields,aliases):
    """Where each field is in an earlier header. Two columns for one field is ambiguous."""
    columns={}
    for field in fields:
        found=[i for i,name in enumerate(header) if plain(name) in aliases.get(field,{plain(field)})]
        if len(found)>1: d.fail('invalid_register','two columns match '+field)
        if found: columns[field]=found[0]
    return columns

def continue_id(ids,kind):
    """The next ID in the register's own style: the last row's prefix, one above its greatest number, same width."""
    if not ids: return next_id([],kind)
    last=re.fullmatch(r'(.*?)(\d+)',ids[-1])
    if not last: d.fail('invalid_register','the last ID has no number to continue from')
    numbers=[m[1] for m in (re.fullmatch(re.escape(last[1])+r'(\d+)',i) for i in ids) if m]
    return last[1]+str(max(map(int,numbers))+1).zfill(len(last[2]))

class Tasks:
    """One task register in the layout it has: standard, extended or earlier."""
    def __init__(self,path):
        required={'id','description','status','source'}; width=len(d.TASK_FIELDS_EXTENDED); markdown=path.suffix=='.md'
        if markdown:
            tables=[t for t in d.markdown_tables(path) if required<=set(match_columns(t.header,d.TASK_FIELDS_EXTENDED,ALIASES))]
            if len(tables)!=1: d.fail('invalid_register',path.name+' must hold exactly one task table')
            self.file=tables[0]
        else: self.file=d.Register(path)
        header=self.file.header
        if markdown: self.layout='earlier'
        elif header==d.TASK_FIELDS: self.layout='standard'
        elif header[:width]==d.TASK_FIELDS_EXTENDED: self.layout='extended'
        else: self.layout='earlier'
        if self.layout!='earlier': self.columns={name:header.index(name) for name in (d.TASK_FIELDS if self.layout=='standard' else d.TASK_FIELDS_EXTENDED)}
        else:
            self.columns=match_columns(header,d.TASK_FIELDS_EXTENDED,ALIASES); missing=required-set(self.columns)
            if missing: d.fail('invalid_register','unexpected '+path.name+' columns; none for '+', '.join(sorted(missing)))
        self.rows=[]; self.unreadable=[]  # rows carry their record index and are matched by it
        for index,(_,_,cells) in enumerate(self.file.records):
            if len(cells)==len(header): self.rows.append((index,{name:cells[i] for name,i in self.columns.items()}))
            else: self.unreadable.append(index)
        if self.unreadable and self.layout!='earlier': d.fail('invalid_register','malformed '+path.name)
        if 'history' in self.columns and self.layout=='earlier' and not all(history_list(row['history']) is not None for _,row in self.rows): del self.columns['history']; self.rows=[(i,{k:v for k,v in row.items() if k!='history'}) for i,row in self.rows]
    def has(self,field): return field in self.columns
    def ids(self): return [cells[self.columns['id']] for _,_,cells in self.file.records if len(cells)>self.columns['id']]
    def duplicates(self):
        ids=self.ids(); return sorted({i for i in ids if ids.count(i)>1})
    def next_id(self):
        ids=self.ids()
        return next_id([{'id':i} for i in ids],'tasks') if self.layout=='standard' else continue_id(ids,'tasks')
    def spelling(self,status):
        """An earlier register keeps its own word for a status."""
        if self.layout=='earlier':
            for _,row in reversed(self.rows):
                if word(row['status'])==status: return row['status']
        return status
    def cells(self,row,base=None):
        cells=list(base) if base else ['']*len(self.file.header)
        for name,value in row.items(): cells[self.columns[name]]=value
        return cells

def history_list(value):
    if not value.strip(): return []
    try: parsed=json.loads(value)
    except ValueError: return None
    return parsed if isinstance(parsed,list) else None

def owner_of(data,kind):
    root,info,studio=d.context(data,earlier=True); owner=root
    if kind=='tasks' and studio and d.fields((studio/'STUDIO.md').read_text()).get('Task register')=='portfolio': owner=studio
    return root,info,owner

def project_ids(root,owner,info):
    """The projects a task in this register can belong to."""
    return {info['Project ID']} if owner==root else {row['Project ID'] for row in d.table(d.read_text(owner/'STUDIO.md'),'projects')}

def task_register(data,upgrading=False):
    """upgrading=True also accepts earlier rows that name no project; the upgrade fills them or asks."""
    root,info,owner=owner_of(data,'tasks'); path=d.task_path(owner); tasks=Tasks(path)
    if owner!=root and not tasks.has('project_id') and not upgrading: d.fail('invalid_register','a portfolio register needs a project column')
    if tasks.has('project_id'):
        valid_ids=project_ids(root,owner,info); blank_ok=upgrading and tasks.layout=='earlier'
        if any(row['project_id'] not in valid_ids and not (blank_ok and not row['project_id'].strip()) for _,row in tasks.rows): d.fail('invalid_register','task refers to an unregistered project')
    validate_tasks([row for _,row in tasks.rows],tasks.layout)
    return root,owner,info,tasks,path

def register(data,kind):
    """Rows of a project register, and whether it has been started."""
    root,info,owner=owner_of(data,kind); name={'time':'TIME.csv','invoice':'INVOICES.csv'}[kind]; path=d.inside(owner,name)
    if path.exists() or d.linked(d.read_text(root/'PROJECT.md'),name): return root,name,d.read_csv(path,d.REGISTERS[name]),True
    if path.with_suffix('.md').exists(): d.fail('earlier_register',path.stem+'.md exists; ask before starting a second register')
    return root,name,[],False

def append(root,name,row):
    """Add one row and change no other byte. The first row creates the register and its PROJECT.md link."""
    path=d.inside(root,name); header=d.REGISTERS[name]
    if path.exists(): return d.commit(root,{name:d.Register(path).append([row[k] for k in header])})
    d.expect_absent(path); label={'TIME.csv':'Time','INVOICES.csv':'Invoice history'}[name]
    d.commit(root,{name:d.csv_bytes([row],header),'PROJECT.md':d.link_record(d.read_text(root/'PROJECT.md'),label,name).encode()})

def validate_tasks(rows,layout):
    if layout=='earlier': return  # rows made under other rules are preserved, not judged
    seen=set()
    for row in rows:
        if not (re.fullmatch(r'T\d{4,}',row['id']) if layout=='standard' else row['id'].strip()) or row['id'] in seen: d.fail('invalid_register','invalid or duplicate permanent ID')
        seen.add(row['id']); history=history_list(row['history']) if row['history'].strip() else None
        if history is None: d.fail('invalid_register','invalid task history')
        # An upgrade does not invent dates or sources the earlier register never had.
        kept=layout=='extended' and any(isinstance(e,dict) and e.get('event')=='upgraded' and e.get('from')=='earlier' for e in history)
        if row['status'] not in (STATUSES if layout=='standard' else EXTENDED_STATUSES): d.fail('invalid_register','invalid task status')
        if not row['project_id'] or not row['description'] or not (row['source'] or kept): d.fail('invalid_register','task identity/provenance incomplete')
        if layout=='extended' and row['waiting_on'].strip() and row['status']!='waiting': d.fail('invalid_register','waiting_on is only for waiting')
        # An upgraded row may wait on someone nobody has named yet; it stays blank and reported, never filled in.
        if row['status']=='waiting' and not row['waiting_on'].strip() and not kept: d.fail('invalid_register','waiting needs waiting_on')
        if kept: continue
        for k in ('created','updated'): d.date_value(row[k])
        for k in ('due','completed','cancelled'):
            if row[k]: d.date_value(row[k])
        if row['status']=='completed' and not row['completed'] or row['status']=='cancelled' and not row['cancelled']: d.fail('invalid_register','task closure date missing')

def validate_rows(rows,kind):
    prefix={'time':'E','invoice':'I'}[kind]; seen=set()
    for row in rows:
        if not re.fullmatch(prefix+r'\d{4,}',row['id']) or row['id'] in seen: d.fail('invalid_register','invalid or duplicate permanent ID')
        seen.add(row['id'])
        if kind=='time':
            d.date_value(row['date']); number(row['hours'],True)
            if not row['description'] or not row['sources']: d.fail('invalid_register','time provenance incomplete')
            try:
                sources=json.loads(row['sources'])
                if not isinstance(sources,list) or not sources or any(not isinstance(v,str) or not v for v in sources): raise ValueError()
            except ValueError: d.fail('invalid_register','invalid time sources JSON')
        else:
            for key in ('base','expenses','total'): number(row[key])
            if number(row['base'])+number(row['expenses'])!=number(row['total']): d.fail('invalid_register','invoice total mismatch')
            if row['status'] not in ('draft','sent','paid','void'): d.fail('invalid_register','invalid invoice status')
            for key in ('period_start','period_end'): d.date_value(row[key])
            for key in ('sent','paid'):
                if row[key]: d.date_value(row[key])
            if not row['currency'] or not row['invoice_number']: d.fail('invalid_register','invoice identity/currency missing')
            try:
                if not isinstance(json.loads(row['history']),list): raise ValueError()
            except ValueError: d.fail('invalid_register','invalid invoice history JSON')

def source(value,root,web=False):
    d.safe_text(value,pipe=web)  # web is the task form
    if re.fullmatch(r'conversation:\d{4}-\d{2}-\d{2}#instruction-\d+',value): d.date_value(value.split(':')[1].split('#')[0]); return value
    if web and re.fullmatch(r'https://[^\s/?#@]+(?:[/?#]\S*)?',value): return value
    earlier='Document model' not in d.fields(d.read_text(root/'PROJECT.md'))
    if re.fullmatch(r'[A-Za-z][\w-]*#\S+' if earlier else r'D\d{6,}#\S+',value):
        if earlier:
            documents=d.Register(d.inside(root,'DOCUMENTS.csv')); column=[plain(name) for name in documents.header].index('id') if 'id' in map(plain,documents.header) else None
            ids={cells[column] for _,_,cells in documents.records if len(cells)>column} if column is not None else set()
        else: ids={r['id'] for r in d.rows_for(root)}
        if value.split('#')[0] not in ids: d.fail('invalid_source','source document ID is not registered')
        return value
    d.fail('invalid_source','source must be a registered document ID#item, an exact conversation instruction token'+(' or an https address' if web else ''))

def next_id(rows,kind):
    return {'tasks':'T','time':'E','invoice':'I'}[kind]+str(max([int(r['id'][1:]) for r in rows],default=0)+1).zfill(4)

def person(value):
    if plain(d.safe_text(value,pipe=True)) in PLACEHOLDERS: d.fail('invalid_input','waiting_on names who; leave an upgraded row blank until someone knows')
    return value

def unresolved(rows): return [row['id'] for row in rows if row.get('status')=='waiting' and not row.get('waiting_on','').strip()]

def need_upgrade(what): d.fail('upgrade_required',what+' needs the extended task layout; offer tasks.upgrade, or leave the register as it is and say what was not recorded')

def note_text(value):
    if not isinstance(value,str) or any(ord(c)<32 and c not in '\n\t' for c in value): d.fail('invalid_input','notes must be plain text')
    return value

def task(verb,data):
    if verb=='upgrade': return upgrade(data)
    if verb=='undo-upgrade': return undo_upgrade(data)
    root,owner,info,tasks,path=task_register(data); project_id=info['Project ID']; name=path.name; extended=tasks.layout=='extended'
    selected=[(i,r) for i,r in tasks.rows if r.get('project_id',project_id)==project_id]
    review={'layout':tasks.layout,'duplicate_ids':tasks.duplicates(),'unreadable_rows':[i+1 for i in tasks.unreadable]} if tasks.layout=='earlier' else {'layout':tasks.layout}
    if extended: review['waiting_on_unknown']=unresolved(r for _,r in selected)
    if verb=='list': return {'tasks':[r for _,r in selected],'project_id':project_id,'register':str(owner/name),'changed':False,**review}
    when=d.date_value(data.get('date',d.today()))
    if verb=='add':
        values=data['task']; provenance=source(values['source'],root,web=True)
        if set(values)-{'description','source','owner','due','related','notes'}: d.fail('invalid_input','unknown task field')
        if values.get('notes') and not extended: need_upgrade('a note')
        for field in ('owner','due','related'):
            if values.get(field) and not tasks.has(field): d.fail('missing_column','this register has no column for '+field)
        duplicates=[r for _,r in selected if r['source']==provenance]
        if duplicates and not data.get('distinct_reason'): d.fail('duplicate_source','source already belongs to '+duplicates[0]['id']+'; link/update or supply user-confirmed distinct_reason')
        row={'id':tasks.next_id(),'project_id':project_id,'description':d.safe_text(values['description'],pipe=True),'owner':values.get('owner','Unassigned'),'due':values.get('due',''),'status':tasks.spelling('open'),'waiting_on':'','notes':note_text(values.get('notes','')),'created':when,'updated':when,'completed':'','cancelled':'','source':provenance,'related':values.get('related',''),'history':d.json_text([{'event':'created','date':when,'distinct_reason':data.get('distinct_reason','')}])}
        if row['due']: d.date_value(row['due'])
        row={k:v for k,v in row.items() if tasks.has(k)}; content=tasks.file.append(tasks.cells(row)); after=[r for _,r in tasks.rows]+[row]
    else:
        matches=[(i,r) for i,r in selected if r['id']==data['id']]
        if len(matches)>1: d.fail('ambiguous_task',data['id']+' is used by more than one row; ask which is meant')
        if not matches: d.fail('unknown_task','task ID not in selected project')
        index,row=matches[0]; before=dict(row); status=word(row['status']) if tasks.layout=='earlier' else row['status']
        if verb=='update':
            changes=dict(data['changes'])
            if set(changes)-{'description','owner','due','related','status','notes','waiting_on'}: d.fail('immutable_field','routine update cannot change identity, provenance or closure dates')
            if not extended and (set(changes)&{'notes','waiting_on'} or changes.get('status') in ('waiting','deferred')): need_upgrade('waiting, deferred or a note')
            for field in changes:
                if not tasks.has(field): d.fail('missing_column','this register has no column for '+field)
                if field=='notes': note_text(changes[field])
                elif field=='due' and changes[field]: d.date_value(changes[field])
                elif field=='description': d.safe_text(changes[field],pipe=True)
                elif field=='waiting_on' and changes[field]: person(changes[field])
            if 'status' in changes:
                target=changes['status']
                if target in ('completed','cancelled') and target!=status: d.fail('invalid_lifecycle','use explicit lifecycle operation')
                if status in ('completed','cancelled') and target!=status: d.fail('invalid_lifecycle','use explicit reopen operation')
                if target not in EXTENDED_STATUSES: d.fail('invalid_input','unknown status')
                if status is None: need_upgrade('changing a status cell that holds more than a status')
                changes['status']=row['status'] if target==status else tasks.spelling(target)
                if extended and target!='waiting': changes.setdefault('waiting_on','')
            if 'waiting_on' in changes and not changes['waiting_on'] and changes.get('status',status)=='waiting': d.fail('invalid_input','waiting needs waiting_on')
            if changes.get('status')=='waiting' and not changes.get('waiting_on',row['waiting_on']).strip(): d.fail('invalid_input','waiting needs waiting_on')
            if all(row[k]==v for k,v in changes.items()): return {'task':row,'changed':False,**review}
            row.update(changes)
        elif verb in ('complete','cancel','reopen'):
            target={'complete':'completed','cancel':'cancelled','reopen':'open'}[verb]
            if status==target: return {'task':row,'changed':False,**review}
            if status is None: need_upgrade('changing a status cell that holds more than a status')
            if verb=='complete' and status=='cancelled': d.fail('invalid_lifecycle','reopen cancelled task first')
            if verb in ('cancel','reopen'):
                d.safe_text(data['reason'],pipe=True)
                if not tasks.has('history'): need_upgrade('keeping the reason to '+verb)
            row['status']=tasks.spelling(target)
            if extended: row['waiting_on']=''
            if verb!='reopen' and tasks.has(target): row[target]=when
        else: d.fail('unknown_operation','unknown task operation')
        if tasks.has('updated'): row['updated']=when
        if tasks.has('history'): row['history']=d.json_text(history_list(row['history'])+[{'event':verb,'date':when,'before':{k:v for k,v in before.items() if k!='history'},'reason':data.get('reason','')}])
        content=tasks.file.replace(index,tasks.cells(row,tasks.file.records[index][2])); after=[r for _,r in tasks.rows]
    validate_tasks(after,tasks.layout)
    if extended: review['waiting_on_unknown']=unresolved(r for _,r in selected)  # after the change
    if not d.dry_run(data): d.commit(owner,{name:content})
    return {'task':row,'changed':not d.dry_run(data),'dry_run':d.dry_run(data),**review}

def proposal(row):
    """Status, who, and whether the cell was already a plain status word. None for what the user must decide."""
    cell=row['status'].strip(); exact=word(cell); status=exact
    now=re.split(r'\bearlier:',cell,maxsplit=1,flags=re.I)[0]  # what follows is an older status
    if not exact:
        found=[(m.start(),word(m[0])) for m in STATUS_PATTERN.finditer(now)]
        if found and found[0][0]==0 and len({s for _,s in found})==1: status=found[0][1]
    who=''
    if status=='waiting':
        said=re.match(r'waiting (?:on|for) ([^.;,:(\n\u2013\u2014]+)',now,re.I)
        who=row.get('waiting_on','').strip() or (said[1].strip() if said else None)
    return status,who,bool(exact)

def upgrade(data):
    """Preview, then apply only to the exact file that was previewed. See docs/records/upgrade.md."""
    root,owner,info,tasks,path=task_register(data,upgrading=True)
    if tasks.layout=='extended': return {'changed':False,'layout':'extended'}
    if tasks.unreadable or tasks.duplicates(): d.fail('needs_repair','fix unreadable rows or duplicate IDs first: '+', '.join(tasks.duplicates() or [str(i+1) for i in tasks.unreadable]))
    extras=[i for i in range(len(tasks.file.header)) if i not in tasks.columns.values()]; names=[tasks.file.header[i] for i in extras]
    if set(names)&set(d.TASK_FIELDS_EXTENDED): d.fail('upgrade_blocked','a column the upgrade cannot read already uses a name it needs: '+', '.join(sorted(set(names)&set(d.TASK_FIELDS_EXTENDED))))
    original=path.read_bytes(); sha=hashlib.sha256(original).hexdigest()
    when=d.date_value(data.get('date',d.today())); answers=data.get('resolutions',{}); lines=[[*d.TASK_FIELDS_EXTENDED,*names]]; mapped=[]; undecided=[]; unchanged=0; upgraded=[]
    if set(answers)-{row['id'] for _,row in tasks.rows}: d.fail('unknown_task','a resolution names a task that is not in the register')
    # A blank project is filled only from a project's own register whose PROJECT.md states one Project ID. Otherwise the user says.
    stated=set(re.findall(r'(?m)^\|\s*Project ID\s*\|\s*([^|\n]*?)\s*\|',d.read_text(root/'PROJECT.md')))
    ids=project_ids(root,owner,info); own=info['Project ID'] if owner==root and len(stated)==1 else ''; no_project=[]
    for index,row in tasks.rows:
        given=answers.get(row['id']) or {}; answer=given if set(given)-{'project_id'} else None
        project=(row.get('project_id','') if row.get('project_id','').strip() else '') or own or given.get('project_id','')
        if given.get('project_id',project)!=project: d.fail('invalid_input',row['id']+' already belongs to '+project)
        if not project: no_project.append(row['id'])
        elif project not in ids: d.fail('invalid_input',project+' is not a project this register can hold; correct PROJECT.md or STUDIO.md first')
        status,who,exact=proposal(row)
        if answer: status=answer['status']; who=answer.get('waiting_on','')
        if status is not None and status not in EXTENDED_STATUSES: d.fail('invalid_input','unknown status for '+row['id'])
        # A blank who is the user's explicit answer that nobody knows yet, not a default.
        decided=status is not None and (status!='waiting' or bool(who) or bool(answer) and 'waiting_on' in answer)
        notes=[] if exact and not (answer and status!=word(row['status'])) else [row['status']]
        if status!='waiting':
            who=''
            if row.get('waiting_on','').strip(): notes.append('Waiting on: '+row['waiting_on'])
        elif who: person(who)
        if row.get('notes'): notes.append(row['notes'])
        if not decided: undecided.append(row['id'])
        if decided and exact and not answer: unchanged+=1
        else: mapped.append({'id':row['id'],'original':row['status'],'status':status,'waiting_on':who or ''})
        new={k:row.get(k,'') for k in d.TASK_FIELDS_EXTENDED}
        new.update(project_id=project,status=status or '',waiting_on=who or '',notes='\n'.join(n for n in notes if n),history=d.json_text(history_list(row.get('history',''))+[{'event':'upgraded','date':when,'from':tasks.layout}]))
        upgraded.append(new); lines.append([*(new[k] for k in d.TASK_FIELDS_EXTENDED),*(tasks.file.records[index][2][i] for i in extras)])
    base=folder='.as-upgrades/'+when+'-tasks-'+sha[:8]; number=1
    while (owner/folder).exists(): number+=1; folder=base+'-'+str(number)  # an earlier backup and its undo record are never reused
    result={'older_versions':OLDER_VERSIONS,'layout':tasks.layout,'source_sha256':sha,'statuses':mapped,'already_plain':unchanged,'needs_decision':undecided,'needs_project':no_project,'waiting_on_unknown':unresolved(upgraded),'saved_to':str(owner/folder),'changed':False,'dry_run':d.dry_run(data)}
    if path.name!='TASKS.csv': result['tasks_md']={'removes':tasks.file.text(),'adds':MOVED}
    if d.dry_run(data): return result
    if data.get('expected_sha256')!=sha: d.fail('conflict','the register is not the one that was previewed; preview again')
    if undecided: d.fail('needs_decision','the user has to decide the status of '+', '.join(undecided))
    if no_project: d.fail('needs_decision','the user has to say which project these belong to: '+', '.join(no_project))
    validate_tasks(upgraded,'extended')
    content=(tasks.file.bom+''.join(d.csv_line(cells,tasks.file.eol) for cells in lines)).encode()
    record={'date':when,'original':path.name,'upgraded':'TASKS.csv','original_sha256':sha,'upgraded_sha256':hashlib.sha256(content).hexdigest()}
    changes={folder+'/original-'+path.name:original,folder+'/upgraded-TASKS.csv':content,'TASKS.csv':content}
    if path.name!='TASKS.csv':
        d.expect_absent(owner/'TASKS.csv'); kept=tasks.file.replaced_by(MOVED)
        changes[path.name]=changes[folder+'/upgraded-'+path.name]=kept; record['kept_sha256']=hashlib.sha256(kept).hexdigest()
        manifest,text=repoint(owner,path.name,'TASKS.csv')
        if text: changes[manifest]=text; record['relinked']=manifest
    changes[folder+'/upgrade.json']=(d.json_text(record)+'\n').encode()
    for target in changes:
        if target.startswith(folder+'/'): d.expect_absent(owner/target)
    d.commit(owner,changes)
    return {**result,'changed':True}

def repoint(owner,old,new):
    """The owner's manifest with its task link moved, or None when it has no such link."""
    name=next(n for n in ('PROJECT.md','STUDIO.md') if (owner/n).exists()); text=d.read_text(owner/name)
    if not d.linked(text,old): return name,None
    return name,text.replace('['+old+']('+old+')','['+new+']('+new+')').replace(']('+old+')',']('+new+')').encode()

def undo_upgrade(data):
    """Put the original bytes back, but only while nothing has been done in the upgraded register."""
    root,info,owner=owner_of(data,'tasks'); active=[]
    for path in sorted((owner/'.as-upgrades').glob('*-tasks-*/upgrade.json'),key=lambda p:(p.parent.name[:10],len(p.parent.name),p.parent.name)):  # -2 before -10
        record=json.loads(d.read_text(d.inside(owner,path.relative_to(owner).as_posix())))
        if 'undone' not in record: active.append((path.parent,record))
    if not active: return {'changed':False}
    current=d.inside(owner,'TASKS.csv'); now_sha=hashlib.sha256(current.read_bytes()).hexdigest() if current.exists() else ''
    folder,record=([a for a in active if a[1]['upgraded_sha256']==now_sha] or active)[-1]  # the upgrade that made the current list
    name=folder.relative_to(owner).as_posix(); original=d.inside(owner,name+'/original-'+record['original']).read_bytes()
    if hashlib.sha256(original).hexdigest()!=record['original_sha256']: d.fail('conflict','the saved original has changed')
    d.read_text(current); edited=[]
    if hashlib.sha256(current.read_bytes()).hexdigest()!=record['upgraded_sha256']:
        rows=lambda path:{cells[0]:cells for _,_,cells in d.Register(path).records}
        was=rows(folder/'upgraded-TASKS.csv'); now=rows(current)
        edited.append('TASKS.csv. Added: '+(', '.join(sorted(set(now)-set(was))) or 'none')+'. Changed: '+(', '.join(sorted(i for i in now if i in was and now[i]!=was[i])) or 'none')+'. Removed: '+(', '.join(sorted(set(was)-set(now))) or 'none'))
    if record['original']!='TASKS.csv':
        kept=d.inside(owner,record['original'])
        if not kept.exists(): edited.append(record['original']+' is gone')
        else:
            now=d.read_text(kept)
            if hashlib.sha256(now.encode()).hexdigest()!=record['kept_sha256']:
                was=d.read_text(d.inside(owner,name+'/upgraded-'+record['original']))
                edited.append(record['original']+':\n'+'\n'.join(line for line in difflib.ndiff(was.splitlines(),now.splitlines()) if line[0] in '+-'))
    if edited: d.fail('changed_since_upgrade','nothing was restored. Changed since the upgrade: '+'\n'.join(edited))
    result={'restores':record['original_sha256'],'from':str(folder),'changed':not d.dry_run(data),'dry_run':d.dry_run(data)}
    if not d.dry_run(data):
        record['undone']=d.date_value(data.get('date',d.today()))
        changes={record['original']:original,name+'/upgrade.json':(d.json_text(record)+'\n').encode()}
        if record['original']!='TASKS.csv':
            changes['TASKS.csv']=None
            if record.get('relinked'):
                manifest,text=repoint(owner,'TASKS.csv',record['original'])
                if text: changes[manifest]=text
        d.commit(owner,changes)
    return result

def earlier_time(verb,data,root,file):
    """TIME.csv in another layout: add a row it can hold, and judge or change no existing one."""
    columns=match_columns(file.header,d.TIME_FIELDS,TIME_ALIASES); missing=set(d.TIME_FIELDS)-{'correction'}-set(columns)
    if missing: d.fail('invalid_register','unexpected TIME.csv columns; none for '+', '.join(sorted(missing)))
    rows=[{k:cells[i] for k,i in columns.items()} for _,_,cells in file.records if len(cells)==len(file.header)]
    ids=[cells[columns['id']] for _,_,cells in file.records if len(cells)>columns['id']]
    if verb=='list': return {'entries':rows,'started':True,'layout':'earlier','unreadable_rows':len(file.records)-len(rows),'changed':False}
    if verb!='append': d.fail('unknown_operation','time supports list and append only')
    values=data['entry']; sources=values['sources']; correction=values.get('correction','')
    if not isinstance(sources,list) or not sources: d.fail('invalid_source','at least one source required')
    for s in sources: source(s,root)
    if correction and 'correction' not in columns: d.fail('missing_column','this register has no column for a correction')
    if correction and ids.count(correction)!=1: d.fail('invalid_correction','original time ID does not exist exactly once')
    # Sources are written the way the register already writes them.
    written=[row['sources'] for row in rows if row['sources'].strip()]
    as_json=bool(written) and all(history_list(v) is not None for v in written)
    row={'id':continue_id(ids,'time'),'date':d.date_value(values['date']),'hours':str(number(values['hours'],True)),'description':d.safe_text(values['description']),'sources':d.json_text(sources) if as_json else '; '.join(sources),'correction':correction}
    row={k:v for k,v in row.items() if k in columns}
    for old in rows:
        if all(old[k]==v for k,v in row.items() if k!='id'): return {'entry':old,'layout':'earlier','changed':False}
    cells=['']*len(file.header)
    for k,v in row.items(): cells[columns[k]]=v
    if not d.dry_run(data): d.commit(root,{'TIME.csv':file.append(cells)})
    return {'entry':row,'layout':'earlier','changed':not d.dry_run(data),'dry_run':d.dry_run(data)}

def time(verb,data):
    root,_,_=owner_of(data,'time'); path=d.inside(root,'TIME.csv')
    if path.exists():
        file=d.Register(path)
        if file.header!=d.TIME_FIELDS: return earlier_time(verb,data,root,file)
    root,name,rows,started=register(data,'time'); validate_rows(rows,'time')
    if verb=='list': return {'entries':rows,'started':started,'changed':False}
    if verb!='append': d.fail('unknown_operation','time supports list and append only')
    values=data['entry']; date=d.date_value(values['date']); hours=str(number(values['hours'],True))
    sources=values['sources']
    if not isinstance(sources,list) or not sources: d.fail('invalid_source','at least one source required')
    for s in sources: source(s,root)
    correction=values.get('correction','')
    if correction and correction not in {r['id'] for r in rows}: d.fail('invalid_correction','original time ID does not exist')
    row={'id':next_id(rows,'time'),'date':date,'hours':hours,'description':d.safe_text(values['description']),'sources':d.json_text(sources),'correction':correction}
    # An exact repeated approved append is an idempotent result, not a new duration.
    for old in rows:
        if all(old[k]==v for k,v in row.items() if k!='id'): return {'entry':old,'changed':False}
    if not d.dry_run(data): append(root,name,row)
    return {'entry':row,'changed':not d.dry_run(data),'dry_run':d.dry_run(data)}

def invoice(verb,data):
    root,name,rows,started=register(data,'invoice'); validate_rows(rows,'invoice')
    if verb=='allocate': return {'id':next_id(rows,'invoice'),'changed':False}
    if verb=='status':
        totals={}
        for row in rows:
            if row['status']=='void': continue
            totals[row['currency']]=str(number(totals.get(row['currency'],'0'))+number(row['total']))
        return {'invoices':rows,'totals_by_currency':totals,'started':started,'changed':False,'billing_inferred':False}
    if verb=='init': return {'register':name,'started':started,'changed':False}
    if verb=='append':
        values=data['invoice']; row={k:'' for k in d.INVOICE_FIELDS}; row.update({k:str(v) for k,v in values.items()})
        if set(values)-set(d.INVOICE_FIELDS) or 'id' in values or 'history' in values: d.fail('invalid_input','unknown or immutable invoice field')
        row.update(id=next_id(rows,'invoice'),status=values.get('status','draft'),history=d.json_text([{'event':'created','date':d.today()}]))
        for key in ('invoice_number','currency'): d.safe_text(row[key])
        for key in ('period_start','period_end'): d.date_value(row[key])
        if row['period_end']<row['period_start']: d.fail('invalid_period','invoice period is reversed')
        for key in ('sent','paid'):
            if row[key]: d.date_value(row[key])
        if row['status']=='paid' and not row['paid']: d.fail('invalid_lifecycle','paid status requires explicit payment date')
        if row['status']=='sent' and not row['sent']: d.fail('invalid_lifecycle','sent status requires explicit sent date')
        if row['correction'] and row['correction'] not in {r['id'] for r in rows}: d.fail('invalid_correction','unknown correction target')
        if row['document_id'] and row['document_id'] not in {r['id'] for r in d.rows_for(root)}: d.fail('invalid_source','invoice document is not registered')
        for old in rows:
            if old['invoice_number']==row['invoice_number']:
                if all(old[k]==v for k,v in row.items() if k not in ('id','history')): return {'invoice':old,'changed':False}
                d.fail('duplicate_invoice','invoice number already exists; correction needs a distinct identity')
        rows.append(row)
    elif verb=='set-lifecycle':
        matches=[r for r in rows if r['id']==data['id']]
        if len(matches)!=1: d.fail('unknown_invoice','invoice ID absent')
        row=matches[0]; event=data['event']; when=d.date_value(data['date'])
        if event not in ('sent','paid','void'): d.fail('invalid_lifecycle','unsupported invoice lifecycle')
        if row['status']=='void' and event!='void': d.fail('invalid_lifecycle','void invoice cannot change lifecycle')
        if row['status']==event and (event=='void' or row[event]==when): return {'invoice':row,'changed':False}
        if event=='sent' and row['status']=='paid': d.fail('invalid_lifecycle','cannot move paid invoice back to sent')
        before=row['status']; row['status']=event
        if event!='void': row[event]=when
        history=json.loads(row['history']); history.append({'event':event,'date':when,'before':before}); row['history']=d.json_text(history)
    else: d.fail('unknown_operation','unknown invoice operation')
    validate_rows(rows,'invoice')
    if not d.dry_run(data):
        if verb=='append': append(root,name,row)
        else: d.commit(root,{name:d.Register(d.inside(root,name)).replace(rows.index(row),[row[k] for k in d.INVOICE_FIELDS])})
    return {'invoice':row,'changed':not d.dry_run(data),'dry_run':d.dry_run(data)}

def dispatch(operation,data):
    kind,verb=operation.split('.',1)
    if kind=='tasks': return task(verb,data)
    if kind=='time': return time(verb,data)
    if kind=='invoice': return invoice(verb,data)
    d.fail('unknown_operation','unknown record operation')
