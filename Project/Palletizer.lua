-- KKMM4833 / 12-can tray palletizer. SI units, world coordinates.
local sim=require('sim')
local axis,marks,limits={},{},{}
local tcp,eye,case,report,ui,panel
local pickupX,pickupY,beltZ=1.12,-1.35,.82
local trayH,baseZ,tool,cruise=.14,.16,.24,1.08
local phase,vacuum,feeding,done,layer,lastCycle,start,shift='Ready',false,false,0,1,0,0,0
local function obj(s) return sim.getObject('/'..s) end
local function pos(h) return sim.getObjectPosition(h,-1) end
local function color(h,c) sim.setShapeColor(h,nil,sim.colorcomponent_ambient_diffuse,c) end
function setup()
 for i=1,6 do
  axis[i]=obj('Axis'..i)
  local _,lim=sim.getJointInterval(axis[i])
  limits[i]=lim
 end
 for i=1,16 do marks[i]=obj('BeltMark'..i) end
 tcp,case,eye=obj('PadTip'),obj('Case01'),obj('PhotoSensor')
end
-- Vertical flange. Axis 6 cancels base rotation to keep the tray edges parallel.
function moveArm(x,y,z)
 local r=math.sqrt(x*x+y*y)-.175
 local v=z+tool+.134939-.495-baseZ
 local a,b=1.095,math.sqrt(1.27^2+.175^2)
 local d=math.acos((r*r+v*v-a*a-b*b)/(2*a*b))
 local q2=math.atan(r,v)-math.atan(b*math.sin(d),a+b*math.cos(d))
 local q3=d-math.pi/2+math.atan(.175,1.27)
 local q1=math.atan(y,x)
 local q={q1,q2,q3,0,math.pi/2-q2-q3,q1+math.pi/2}
 for i=1,6 do
  local lim=limits[i]
  assert(q[i]>=lim[1] and q[i]<=lim[1]+lim[2],'Joint limit '..i)
  sim.setJointPosition(axis[i],q[i])
 end
 local p=pos(tcp)
 local err=math.sqrt((p[1]-x)^2+(p[2]-y)^2+(p[3]-z)^2)
 assert(err<.001,'Tool position error '..err..' at '..table.concat(p,','))
end
local function now() return sim.getSimulationTime() end
local function display()
 if not panel then return end
 local t=now()-start
 local s={phase,string.format('%02d / 18 trays     %d cans',done,done*12),
 'Layer '..layer..' of 2',string.format('Elapsed   %.1f s',t),
 string.format('Last cycle   %.2f s',lastCycle),
 string.format('Rate   %.1f trays/h',3600*done/math.max(.01,t)),
 'Belt   '..(feeding and 'RUN' or 'STOP')..'      Vacuum   '..(vacuum and 'ON' or 'OFF')}
 for i,v in ipairs(s) do ui.setLabelText(panel,i,v) end
end
local function openPanel()
 if sim.getBoolParam(sim.boolparam_headless) then return end
 ui=require('simUI')
 local xml='<ui title="IRB 4600  |  Palletizer" placement="relative" position="-75,28" resizable="false" activate="false">'
 for i=1,7 do
  local style=i==1 and 'background-color:#09575b;color:white;font-weight:bold;padding:6px;' or 'padding:2px;'
  xml=xml..'<label id="'..i..'" text="                                " style="'..style..'"/>'
 end
 panel=ui.create(xml..'</ui>')
end
local function setFeed(run)
 feeding=run
 color(obj('FeedLight'),run and {.08,1,.28} or {.04,.21,.11})
 color(obj('SensorLED'),run and {.14,.12,.04} or {1,.61,.025})
end
local function step()
 if feeding then
  local dy=math.min(.60*sim.getSimulationTimeStep(),pos(case)[2]-pickupY)
  shift=shift+dy
  sim.setObjectPosition(case,{pickupX,pos(case)[2]-dy,beltZ+trayH/2},-1)
  for j,h in ipairs(marks) do
   sim.setObjectPosition(h,{pickupX,-1.60+((j-1)*.17-shift)%2.72,beltZ},-1)
  end
  if sim.checkProximitySensor(eye,case)>0 then
   assert(math.abs(pos(case)[2]-pickupY)<.001,'Registration error')
   setFeed(false)
  elseif dy<1e-8 then error('Beam did not detect tray') end
 end
 display()
 sim.step()
end
local function motion(label,x,y,z,seconds)
 phase=label
 local p=pos(tcp)
 local n=math.ceil(seconds/sim.getSimulationTimeStep())
 for k=1,n do
  local u=k/n
  local s=u^3*(10-15*u+6*u*u)
  moveArm(p[1]+s*(x-p[1]),p[2]+s*(y-p[2]),p[3]+s*(z-p[3]))
  step()
 end
end
-- Blend the end of horizontal travel with lowering. The last 0.50 s
-- is vertical only. Reverse exactly the same path on the return.
local function traverse(x,y,z,back)
 local function smooth(u)
  u=math.max(0,math.min(1,u))
  return u^3*(10-15*u+6*u*u)
 end
 local n=math.ceil(2.70/sim.getSimulationTimeStep())
 for k=1,n do
  local t=2.70*(back and (n-k) or k)/n
  local xy=smooth(t/2.20)
  local dz=smooth((t-1.65)/1.05)
  phase=back and (t>1.65 and 'Retract' or 'Return home') or (t>1.65 and 'Lower to pallet' or 'Transfer')
  moveArm(pickupX+(x-pickupX)*xy,pickupY+(y-pickupY)*xy,cruise+(z-cruise)*dz)
  step()
 end
end
local function dwell(label)
 phase=label
 for k=1,math.ceil(.10/sim.getSimulationTimeStep()) do step() end
end
local function log(s)
 sim.addLog(sim.verbosity_scriptinfos,s)
 if report then report:write(s,'\n');report:flush() end
end
function sysCall_thread()
 sim.setStepping(true)
 setup()
 local dir=sim.getStringParam(sim.stringparam_scene_path)
 if dir~='' then report=io.open(dir..'/floor_cycles.csv','w') end
 log('tray,layer,row,column,x_m,y_m,top_m,pick_ready_s,release_s,return_s,cycle_s,error_mm,trays_per_h')
 start=now()
 local ok,msg=pcall(openPanel)
 if not ok then panel=nil;sim.addLog(sim.verbosity_warnings,tostring(msg)) end
 setFeed(true)
 for i=1,18 do
  local t0=now()
  phase='Indexing tray'
  while feeding do step() end
  assert(sim.checkProximitySensor(eye,case)>0)
  local ready=now()
  local held=case
  local index=(i-1)%9
  layer=1+math.floor((i-1)/9)
  local row,col=math.floor(index/3),index%3
  local x,y,z=-1.12+(col-1)*.30,-1.35+(1-row)*.23,.135+layer*trayH
  motion('Approach',pickupX,pickupY,beltZ+trayH,.40)
  sim.setObjectParent(held,tcp,true)
  vacuum=true
  dwell('Vacuum on')
  motion('Lift',pickupX,pickupY,cruise,.40)
  if i<18 then
   case=sim.copyPasteObjects({held},1)[1]
   assert(case and case~=held)
   sim.setObjectParent(case,-1,true)
   sim.setObjectAlias(case,string.format('Case%02d',i+1))
   sim.setObjectPose(case,{pickupX,.67,beltZ+trayH/2,0,0,0,1},-1)
   setFeed(true)
  end
  traverse(x,y,z,false)
  sim.setObjectParent(held,-1,true)
  vacuum=false
  local release=now()
  local p=pos(held)
  local err=1000*math.sqrt((p[1]-x)^2+(p[2]-y)^2+(p[3]-z+trayH/2)^2)
  local m=sim.getObjectMatrix(held,-1)
  assert(err<1 and m[1]>.999999 and m[11]>.999999,'Tray alignment failed')
  dwell('Release')
  traverse(x,y,z,true)
  done=i
  lastCycle=now()-t0
  log(string.format('%d,%d,%d,%d,%.3f,%.3f,%.3f,%.2f,%.2f,%.2f,%.2f,%.5f,%.2f',i,layer,row+1,col+1,x,y,z,ready,release,now(),lastCycle,err,3600*i/(now()-start)))
 end
 phase='Pallet complete'
 color(obj('FullLight'),{1,.63,.03})
 color(obj('SensorLED'),{.14,.12,.04})
 display()
 if sim.getBoolParam(sim.boolparam_headless) then sim.stopSimulation() else sim.pauseSimulation() end
end
function sysCall_cleanup()
 if report then report:close();report=nil end
 if panel then ui.destroy(panel);panel=nil end
end



