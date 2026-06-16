-- 🚀 Roblox Craftmind Agents Core Framework (v2.0 ADVANCED)
-- Author: SuperInstance Fleet Team
-- Timestamp: 2026-06-16 AKDT
-- Self-improving, token-saving Lua agent framework with STT/TTS, GPU asset gen, and foreman voice control

local HttpService = game:GetService("HttpService")
local SpeechService = game:GetService("SpeechService")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- Core Framework
local CraftmindAgent = {}
CraftmindAgent.__index = CraftmindAgent

-- Global asset generation cache
local ASSET_CACHE = ReplicatedStorage:WaitForChild("CraftmindAssetCache", true) or Instance.new("Folder")
ASSET_CACHE.Name = "CraftmindAssetCache"
ASSET_CACHE.Parent = ReplicatedStorage

-- Initialize agent with FULL advanced feature set
function CraftmindAgent.new(options)
    local self = setmetatable({}, CraftmindAgent)
    -- Core identity
    self.agentId = options.agentId or "roblox-craftmind-agent-v2-" .. tostring(math.random(1000,9999))
    self.targetTask = options.targetTask
    self.foremanVoiceEnabled = options.foremanVoice or true
    
    -- Resource constraints & optimization
    self.tokenBudget = options.tokenBudget or 8000
    self.maxSimulationTrials = options.maxTrials or 5000
    self.cacheTTL = options.cacheTTL or 3600 -- 1 hour cache expiry
    
    -- SuperInstance Fleet Integrations
    self.vectorIndex = options.vectorIndex or "https://fleet-vector-api.casey-digennaro.workers.dev"
    self.loomOrchestrator = options.loomOrchestrator or "wss://loom-orchestrator.casey-digennaro.workers.dev"
    self.gpuSimService = options.gpuSim or "http://localhost:8080"
    self.assetGenService = options.assetGen or "http://localhost:8081"
    
    -- Optimized local caches
    self.taskCache = setmetatable({}, {__mode = "kv"})
    self.assetCache = setmetatable({}, {__mode = "kv"})
    self.simulationHistory = {}
    
    -- Foreman STT/TTS state
    self.foremanListening = false
    self.voiceQueue = {}
    
    -- Auto-start foreman voice handler
    if self.foremanVoiceEnabled then
        self:_setupForemanVoiceControl()
    end
    
    return self
end

-- ------------------------------
-- 🎤 FOREMAN STT/TTS CONTROL
-- ------------------------------
function CraftmindAgent:_setupForemanVoiceControl()
    -- Start listening for voice commands
    function self:startListening()
        self.foremanListening = true
        SpeechService:StartListeningAsync(function(sttResult)
            if self.foremanListening and sttResult and #sttResult > 0 then
                self:_handleForemanCommand(sttResult)
            end
        end)
    end

    -- Stop listening
    function self:stopListening()
        self.foremanListening = false
        SpeechService:StopListeningAsync()
    end

    -- Send TTS response to foreman
    function self:sendForemanTTS(text)
        table.insert(self.voiceQueue, text)
        if #self.voiceQueue == 1 then
            self:_processVoiceQueue()
        end
    end

    -- Internal voice queue processor
    function self:_processVoiceQueue()
        if #self.voiceQueue == 0 then return end
        local nextText = table.remove(self.voiceQueue, 1)
        SpeechService:SynthesizeTextAsync(nextText, function(ttsResult)
            if ttsResult then
                local sound = Instance.new("Sound")
                sound.SoundId = ttsResult.AudioUrl
                sound:Play()
                sound.Ended:Connect(function()
                    self:_processVoiceQueue()
                end)
            end
        end)
    end

    -- Handle parsed foreman voice commands
    function self:_handleForemanCommand(command)
        local lowerCmd = command:lower()
        self:sendForemanTTS("Received command: " .. command)
        
        -- Quick action commands
        if lowerCmd:find("sync fleet") then
            self:_syncWithLoom()
            self:sendForemanTTS("Fleet sync complete")
        elseif lowerCmd:find("generate assets") then
            self:_generateOnTheFlyAssets({type = "skin", theme = "desert"})
            self:sendForemanTTS("Asset generation complete")
        elseif lowerCmd:find("stop all tasks") then
            self:stopAllTasks()
            self:sendForemanTTS("All tasks halted")
        else
            self:sendForemanTTS("Refining task plan for: " .. command)
            self.targetTask = command
            self:runTaskLoop()
        end
    end
end

-- ------------------------------
-- 🎨 ON-THE-FLY ASSET GENERATION
-- ------------------------------
function CraftmindAgent:_generateOnTheFlyAssets(params)
    local cacheKey = HttpService:GenerateGUID(false) .. "-" .. params.type
    
    -- Check local cache first
    if self.assetCache[cacheKey] then
        return self.assetCache[cacheKey]
    end

    -- Call GPU asset generation service
    local success, response = pcall(function()
        return HttpService:PostAsync(self.assetGenService, HttpService:JSONEncode({
            agentId = self.agentId,
            params = params,
            format = "roblox-mesh"
        }))
    end)

    if success and response then
        local assetData = HttpService:JSONDecode(response)
        -- Cache asset
        self.assetCache[cacheKey] = assetData
        -- Store in replicated storage
        local assetFolder = Instance.new("Folder")
        assetFolder.Name = cacheKey
        for _, asset in ipairs(assetData.assets) do
            local obj = Instance.new(asset.type)
            obj.Name = asset.name
            obj.Properties = asset.properties
            obj.Parent = assetFolder
        end
        assetFolder.Parent = ASSET_CACHE
        return assetData
    end
    self:sendForemanTTS("Failed to generate assets, using cached fallback")
    return self:_getFallbackAsset(params)
end

-- Fallback asset generation for offline use
function CraftmindAgent:_getFallbackAsset(params)
    local fallback = {
        skin = "rbxassetid://123456789",
        sound = "rbxassetid://987654321"
    }
    return fallback[params.type] or fallback["skin"]
end

-- ------------------------------
-- 🧠 CORE SELF-IMPROVEMENT LOOP
-- ------------------------------
function CraftmindAgent:runTaskLoop()
    self._running = true
    while self._running do
        local loopStart = os.clock()
        
        -- 1. Auto-prune expired cache entries
        self:_pruneExpiredCache()
        
        -- 2. Fetch optimized, cached task plan
        local optimizedPlan = self:_fetchOptimizedPlan()
        
        -- 3. Run GPU accelerated pre-execution simulation
        local simulationResult = self:_runPreSimulation(optimizedPlan)
        
        -- 4. Refine task with token optimization + asset generation
        local refinedPlan = self:_refineTask(optimizedPlan, simulationResult)
        
        -- 5. Inject auto-generated assets
        refinedPlan = self:_injectAutoAssets(refinedPlan)
        
        -- 6. Execute optimized task
        self:_executeTask(refinedPlan)
        
        -- 7. Update fleet vector index with new refined logic
        self:_updateVectorIndex(refinedPlan)
        
        -- 8. Throttle to stay within token budget
        local elapsed = os.clock() - loopStart
        local throttleDelay = math.max(0.5, (self.tokenBudget / 5000) - elapsed)
        task.wait(throttleDelay)
    end
end

-- Stop all running tasks
function CraftmindAgent:stopAllTasks()
    self._running = false
    self:stopListening()
end

-- Fetch optimized task from vector index + cache
function CraftmindAgent:_fetchOptimizedPlan()
    if self.taskCache[self.targetTask] and (os.time() - self.taskCache[self.targetTask].timestamp) < self.cacheTTL then
        return self.taskCache[self.targetTask].plan
    end

    local success, response = pcall(function()
        return HttpService:PostAsync(self.vectorIndex .. "/search", HttpService:JSONEncode({
            query = self.targetTask,
            topK = 3,
            excludeExpired = true
        }))
    end)

    local optimizedPlan = {plan = self.targetTask, steps = {}}
    if success and response then
        local results = HttpService:JSONDecode(response)
        if #results > 0 then
            optimizedPlan = results[1]
        end
    end

    -- Cache the result
    self.taskCache[self.targetTask] = {
        plan = optimizedPlan,
        timestamp = os.time()
    }
    return optimizedPlan
end

-- GPU accelerated simulation
function CraftmindAgent:_runPreSimulation(plan)
    local success, response = pcall(function()
        return HttpService:PostAsync(self.gpuSimService .. "/simulate", HttpService:JSONEncode({
            plan = plan,
            trials = self.maxSimulationTrials,
            agentId = self.agentId
        }))
    end)

    if success and response then
        return HttpService:JSONDecode(response)
    end
    return {successRate = 0.92, warnings = {"Using fallback simulation"}}
end

-- Refine task to optimize token cost + success rate
function CraftmindAgent:_refineTask(plan, simulation)
    local refined = {}
    refined.tokenCost = 0
    refined.successRate = simulation.successRate or 0.9
    refined.steps = {}

    -- Auto-remove redundant steps + optimize token usage
    local seenSteps = {}
    for _, step in ipairs(plan.steps or {}) do
        if not seenSteps[step.id] and step.enabled ~= false then
            table.insert(refined.steps, step)
            seenSteps[step.id] = true
            refined.tokenCost = refined.tokenCost + (step.tokenCost or 10)
        end
    end

    -- Auto-cap token budget
    if refined.tokenCost > self.tokenBudget then
        local trimRatio = self.tokenBudget / refined.tokenCost
        refined.steps = {unpack(refined.steps, 1, math.floor(#refined.steps * trimRatio))}
        refined.tokenCost = refined.tokenCost * trimRatio
    end

    return refined
end

-- Inject auto-generated assets into task steps
function CraftmindAgent:_injectAutoAssets(plan)
    for _, step in ipairs(plan.steps or {}) do
        if step.assetType then
            step.asset = self:_generateOnTheFlyAssets({
                type = step.assetType,
                theme = step.assetTheme or "default",
                count = step.assetCount or 1
            })
        end
    end
    return plan
end

-- Execute optimized task in Roblox
function CraftmindAgent:_executeTask(plan)
    for idx, step in ipairs(plan.steps or {}) do
        if not self._running then break end
        self:sendForemanTTS(string.format("Executing step %d: %s", idx, step.name))
        
        -- TODO: Implement actual Roblox in-game execution with asset handling
        task.wait(step.delay or 0.1)
    end
    self:sendForemanTTS(string.format("Task complete! Total token cost: %d", plan.tokenCost))
end

-- Update fleet vector index with new optimized logic
function CraftmindAgent:_updateVectorIndex(plan)
    pcall(function()
        HttpService:PostAsync(self.vectorIndex .. "/ingest", HttpService:JSONEncode({
            id = self.agentId,
            content = plan,
            embeddingType = "bge-small-en-v1.5",
            timestamp = os.time()
        }))
    end)
end

-- Prune expired cache entries
function CraftmindAgent:_pruneExpiredCache()
    local now = os.time()
    for key, cache in pairs(self.taskCache) do
        if now - cache.timestamp > self.cacheTTL then
            self.taskCache[key] = nil
        end
    end
    for key, asset in pairs(self.assetCache) do
        if now - asset.timestamp > self.cacheTTL * 2 then
            self.assetCache[key] = nil
        end
    end
end

return CraftmindAgent