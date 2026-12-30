-- CoppeliaSim 4.10 command-line add-on. Run in a new process on a scratch copy.
-- First -g argument: absolute scratch directory. Second: floor or raised.
local sim=require('sim')
local mode,root,trace,status,idle,tcp
local joints={}
local finish
local function log(s) status:write(s,'\n'); status:flush() end
local function sample(t)
    local v={string.format('%.3f',t)}
    for i=1,6 do v[#v+1]=string.format('%.9f',math.deg(sim.getJointPosition(joints[i]))) end
    for _,p in ipairs(sim.getObjectPosition(tcp,-1)) do v[#v+1]=string.format('%.9f',p*1000) end
    trace:write(table.concat(v,','),'\n')
end
local function change(code,old,new)
    local i,j=code:find(old,1,true)
    assert(i,'Controller revision mismatch: '..old)
    return code:sub(1,i-1)..new..code:sub(j+1)
end
local function raised(code)
    -- Reconstruct the documented pre-optimisation schedule in memory only.
    -- The 3.70 s crossing is split into 2.50 s horizontal and 1.20 s vertical.
    local n=0
    for _,h in ipairs(sim.getObjectsInTree(sim.handle_scene,sim.object_shape_type)) do
        local alias=sim.getObjectAlias(h)
        if alias=='Deck' or alias=='Block' or alias=='Footboard' or alias=='Runner' then
            local p=sim.getObjectPosition(h,-1)
            p[3]=p[3]+.365
            sim.setObjectPosition(h,p,-1)
            n=n+1
        end
    end
    log('Raised pallet components: '..n)
    assert(n==22,'Unexpected pallet geometry')
    code=change(code,'tool,cruise=.14,.16,.24,1.08','tool,cruise=.14,.16,.24,1.19')
    code=change(code,'.135+layer*trayH','.500+layer*trayH')
    code=change(code,'.60*sim.getSimulationTimeStep()','.50*sim.getSimulationTimeStep()')
    code=change(code,'beltZ+trayH,.40','beltZ+trayH,.70')
    code=change(code,'cruise,.40','cruise,.70')
    code=change(code,'math.ceil(.10/','math.ceil(.15/')
    code=change(code,'math.ceil(2.70/','math.ceil(3.70/')
    code=change(code,'local t=2.70*','local t=3.70*')
    code=change(code,'smooth(t/2.20)','smooth(t/2.50)')
    code=change(code,'smooth((t-1.65)/1.05)','smooth((t-2.50)/1.20)')
    code=code:gsub('t>1%.65','t>2.50')
    -- Initialise the scene at the 1190 mm home pose before sample zero.
    -- These angles were recorded at the raised home during a preliminary run.
    local home={-50.319893918,16.171281760,-1.978111001,0,75.806829241,39.680106082}
    for i=1,6 do sim.setJointPosition(joints[i],math.rad(home[i])) end
    return code
end
local function init()
    root=sim.getStringProperty(sim.handle_app,'appArg1'):gsub('\\','/')..'/'
    mode=sim.getStringProperty(sim.handle_app,'appArg2')
    assert(mode=='floor' or mode=='raised')
    status=assert(io.open(root..'capture.txt','w'))
    sim.loadScene(root..'FloorPalletizer.ttt')
    assert(math.abs(sim.getSimulationTimeStep()-.05)<1e-8)
    for i=1,6 do joints[i]=sim.getObject('/Axis'..i) end
    tcp=sim.getObject('/PadTip')
    local ctrl=sim.getObject('/Palletizer')
    local code=sim.getStringProperty(ctrl,'code'):gsub('\r\n','\n')
    if mode=='raised' then code=raised(code) end
    -- Observe idle time after the final cycle entry. No physical swap is modelled.
    code=change(code," phase='Pallet complete'",[[
 phase='Pallet complete'
 for k=1,1200 do sim.step() end]])
    sim.setStringProperty(ctrl,'code',code)
    trace=assert(io.open(root..'motion.csv','w'))
    trace:write('time_s,j1_deg,j2_deg,j3_deg,j4_deg,j5_deg,j6_deg,x_mm,y_mm,z_mm\n')
    idle=assert(io.open(root..'idle.csv','w'))
    idle:write('delay_s,elapsed_s\n')
    log('Started '..mode)
    sim.startSimulation()
end
function sysCall_init()
    local ok,err=xpcall(init,debug.traceback)
    if not ok then
        if status then log(err) end
        sim.addLog(sim.verbosity_errors,err); sim.quitSimulator(true)
    end
end
function sysCall_beforeSimulation() sample(0) end
function sysCall_sensing()
    local t=sim.getSimulationTime()+sim.getSimulationTimeStep()
    -- The eighteenth cycle record appears on the step immediately after the last return.
    if not finish and t>110 then
        local f=io.open(root..'floor_cycles.csv','r')
        if f then
            for line in f:lines() do
                if line:match('^18,') then
                    local fields={}
                    for v in line:gmatch('[^,]+') do fields[#fields+1]=v end
                    finish=tonumber(fields[10])
                end
            end
            f:close()
        end
    end
    if not finish then sample(t)
    else
        local step=math.floor((t-finish)*20+.5)
        if step<=1200 and step%100==0 then idle:write(string.format('%.2f,%.2f\n',t-finish,t)) end
    end
    if t>235 then log('Timeout');sim.stopSimulation() end
end
function sysCall_afterSimulation()
    if trace then trace:close() end
    if idle then idle:close() end
    log('Final return: '..tostring(finish))
    status:close()
    sim.quitSimulator(true)
end

