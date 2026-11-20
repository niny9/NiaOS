import copy, json, sys, unittest, tempfile, subprocess
from pathlib import Path
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B/'scripts'))
import product_os as p
class Contracts(unittest.TestCase):
 def setUp(self):self.d=json.loads((B/'examples/synthetic.json').read_text())
 def test_valid(self):self.assertTrue(p.validate(self.d)['valid'])
 def test_sources_required(self):self.d['facts'][0]['source_ids']=['missing'];self.assertRaises(p.Invalid,p.validate,self.d)
 def test_no_promotion_without_receipt(self):self.d['facts'][0]['status']='verified';self.assertRaises(p.Invalid,p.validate,self.d)
 def test_duplicate_sources(self):self.d['sources']*=2;self.assertRaises(p.Invalid,p.validate,self.d)
 def test_matrix_research_required(self):self.d.pop('research');self.assertFalse(p.gate(self.d,'matrix')['ready'])
 def test_matrix_diagnosis_not_research(self):self.d['research']={'needs':'diagnosis'};self.assertFalse(p.gate(self.d,'matrix')['ready'])
 def test_missing_internal_search_explicit(self):self.assertTrue(p.gate(self.d,'matrix')['notes'])
 def test_prd(self):self.assertEqual(p.route(self.d['decision'])['branch'],'PRD')
 def test_brd(self):self.d['decision']['external_system_change']=True;self.assertEqual(p.route(self.d['decision'])['branch'],'BRD')
 def test_self(self):self.d['decision'].update(can_self_deliver=True,own_system_change=False);self.assertEqual(p.route(self.d['decision'])['branch'],'SELF');self.assertFalse(p.gate(self.d,'document')['ready'])
 def test_conflicting_route(self):self.d['decision']['can_self_deliver']=True;self.assertRaises(p.Invalid,p.route,self.d['decision'])
 def test_no_human_decision(self):self.d['decision'].pop('decided_by');self.assertRaises(p.Invalid,p.route,self.d['decision'])
 def test_no_bool_coercion(self):self.d['decision']['can_self_deliver']='false';self.assertRaises(p.Invalid,p.route,self.d['decision'])
 def test_zero_budget_permitted(self):self.assertTrue(p.gate(self.d,'experiment')['ready'])
 def test_no_budget_blocks(self):self.d['experiment'].pop('budget');self.assertFalse(p.gate(self.d,'experiment')['ready'])
 def test_delivery_missing_branch(self):self.d.pop('git_branch');self.assertFalse(p.gate(self.d,'delivery')['ready'])
 def test_deploy_is_not_test(self):self.d['deployment'].pop('receipt');self.assertFalse(p.gate(self.d,'test')['ready'])
 def test_retest_change_is_descriptive(self):r=p.retest(self.d['baseline'],self.d['retest']);self.assertAlmostEqual(r['change_pp'],5);self.assertIn('no causal',r['conclusion'])
 def test_retest_every_contract_field(self):
  for key in p.METRIC_KEYS:
   r=copy.deepcopy(self.d['retest']);v=r['metric'][key]
   r['metric'][key]=not v if type(v) is bool else v+1 if type(v) is int else {'other':'filter'} if isinstance(v,dict) else v+' changed'
   with self.subTest(key=key):self.assertRaises(p.Invalid,p.retest,self.d['baseline'],r)
 def test_denominator_zero(self):self.d['retest']['denominator']=0;self.assertRaises(p.Invalid,p.retest,self.d['baseline'],self.d['retest'])
 def test_nan(self):self.d['retest']['numerator']=float('nan');self.assertRaises(p.Invalid,p.retest,self.d['baseline'],self.d['retest'])
 def test_calibration_not_before_after(self):self.assertRaises(p.Invalid,p.calibration,self.d)
 def test_proxy_not_business_roi(self):
  self.d.update(validated=True,experiment_ref='x',analysis_ref='y',causal_design_reviewed=True,expected_increment=100,observed_increment=80,total_cost=40,money_unit='CNY')
  self.assertEqual(p.calibration(self.d)['roi'],1)
  self.d['baseline']['metric']['proxy']=self.d['retest']['metric']['proxy']=True
  self.assertRaises(p.Invalid,p.calibration,self.d)
 def test_asset_unknown_not_zero(self):
  d={k:'trace' for k in ('task','original_judgment','ai_help','human_changes','user_of_result','observed_change')};self.assertIsNone(p.asset_review(d)['net_minutes_saved'])
  d.update(equal_quality=True,manual_baseline_minutes=60,preparation_minutes=5,execution_minutes=10,verification_minutes=10,rework_minutes=5,maintenance_minutes=5,model_cost=1)
  self.assertEqual(p.asset_review(d)['net_minutes_saved'],25)
 def test_event_idempotency_and_conflict(self):
  e={'id':'e1','status':'reported','artifact_ref':'doc','observed_at':'2026-11-20'};d=p.record(self.d,e);self.assertEqual(p.record(d,e),d)
  e['artifact_ref']='other';self.assertRaises(p.Invalid,p.record,d,e)
 def test_cli_and_output_guard(self):
  r=subprocess.run([sys.executable,str(B/'scripts/product_os.py'),'gate',str(B/'examples/synthetic.json'),'matrix'],capture_output=True,text=True);self.assertEqual(r.returncode,0)
  with tempfile.TemporaryDirectory() as t:
   f=Path(t)/'state.json';p.save_new(f,self.d);self.assertRaises(FileExistsError,p.save_new,f,self.d)
if __name__=='__main__':unittest.main()
