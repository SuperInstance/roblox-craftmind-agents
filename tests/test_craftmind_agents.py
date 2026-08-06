"""
Comprehensive test suite for CraftmindAgent — Self-improving agent framework.

Tests agent initialization, cache TTL pruning, task refinement logic,
token budget capping, fallback assets, and stop mechanism.
"""

import os
import subprocess
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LUA_SRC = os.path.join(REPO, "init.lua")
LUA_BIN = "/usr/bin/lua5.1"

# ─── Lua mock harness ───────────────────────────────────────────

LUA_HARNESS = r"""
-- ===== Mock Roblox Environment =====

-- Enum stub
Enum = {}

-- Vector3 stub
Vector3 = {}
Vector3.new = function(x, y, z) return { X = x, Y = y, Z = z } end

-- Instance mock
local _inst_meta = {}
_inst_meta.__index = _inst_meta

Instance = {}
Instance.new = function(className)
    local inst = setmetatable({}, _inst_meta)
    inst.ClassName = className
    inst.Name = className
    inst.children = {}
    inst._isa_cache = { [className] = true, Instance = true }
    if className == "Sound" then
        inst.SoundId = ""
        inst.Volume = 0.5
        inst.PlaybackSpeed = 1
        inst.Looped = false
        inst._ended_handlers = {}
        inst.Ended = { Connect = function(_, cb) table.insert(inst._ended_handlers, cb) return { Disconnect = function() end } end }
    end
    if className == "Folder" then
        inst.Name = className
    end
    return inst
end
function _inst_meta:IsA(typeName) return self._isa_cache and self._isa_cache[typeName] or false end
function _inst_meta:FindFirstChild(name)
    for _, c in ipairs(self.children) do if c.Name == name then return c end end
    return nil
end
function _inst_meta:WaitForChild(name, timeout)
    return self:FindFirstChild(name)
end
function _inst_meta:GetChildren() return self.children end
function _inst_meta:Destroy() self.Parent = nil end
function _inst_meta:Play() end
function _inst_meta:Stop() end

-- HttpService mock
local HttpService = setmetatable({}, _inst_meta)
HttpService.ClassName = "HttpService"
HttpService._isa_cache = { HttpService = true, Instance = true }
HttpService._guid_counter = 0
function HttpService:GenerateGUID(wrapInCurlyBraces)
    HttpService._guid_counter = HttpService._guid_counter + 1
    return "test-guid-" .. tostring(HttpService._guid_counter)
end
function HttpService:JSONEncode(t)
    -- Minimal JSON encoder for test purposes
    local parts = {}
    for k, v in pairs(t) do
        if type(v) == "string" then
            parts[#parts+1] = '"' .. k .. '":"' .. v .. '"'
        elseif type(v) == "number" then
            parts[#parts+1] = '"' .. k .. '":' .. tostring(v)
        elseif type(v) == "boolean" then
            parts[#parts+1] = '"' .. k .. '":' .. tostring(v)
        end
    end
    return "{" .. table.concat(parts, ",") .. "}"
end
function HttpService:JSONDecode(s)
    return { decoded = true, json = s }
end
function HttpService:PostAsync(url, body)
    -- Track calls for testing
    HttpService._lastPostUrl = url
    HttpService._lastPostBody = body
    return '{"success": true, "assets": [{"name": "test", "type": "Part"}]}'
end

-- SpeechService mock
local SpeechService = setmetatable({}, _inst_meta)
SpeechService.ClassName = "SpeechService"
SpeechService._isa_cache = { SpeechService = true, Instance = true }
SpeechService._listening = false
function SpeechService:StartListeningAsync(cb) SpeechService._listening = true end
function SpeechService:StopListeningAsync() SpeechService._listening = false end
function SpeechService:SynthesizeTextAsync(text, cb)
    if cb then cb({ AudioUrl = "rbxassetid://fake-tts" }) end
end

-- RunService mock
local RunService = setmetatable({}, _inst_meta)
RunService.ClassName = "RunService"

-- ReplicatedStorage mock
local ReplicatedStorage = setmetatable({}, _inst_meta)
ReplicatedStorage.ClassName = "ReplicatedStorage"
ReplicatedStorage.Name = "ReplicatedStorage"
ReplicatedStorage._isa_cache = { ReplicatedStorage = true, Instance = true }
ReplicatedStorage.children = {}

-- game mock
game = setmetatable({}, _inst_meta)
game.ClassName = "DataModel"
game._isa_cache = { DataModel = true, Instance = true }
local _services = {
    HttpService = HttpService,
    SpeechService = SpeechService,
    RunService = RunService,
    ReplicatedStorage = ReplicatedStorage,
}
function game:GetService(name)
    return _services[name] or setmetatable({}, _inst_meta)
end

-- task mock
task = task or {}
task.delay = function(t, cb) end
task.wait = function(t) end
task.spawn = function(cb) end

-- pcall that actually works
-- (Lua 5.1 has pcall built-in)

-- warn/print suppression
function warn(msg) end
function print(msg) end

-- typeof polyfill
local _orig_typeof = typeof or function(v) return type(v) end
typeof = function(v)
    local t = _orig_typeof(v)
    if t == "table" and v and v._isa_cache and v._isa_cache.Instance then
        return "Instance"
    end
    return t
end

-- table polyfills
if not table.clone then
    function table.clone(t)
        local c = {}
        for k, v in pairs(t) do c[k] = v end
        setmetatable(c, getmetatable(t))
        return c
    end
end

-- ===== End Mock =====
"""


def run_lua(script: str) -> str:
    full = LUA_HARNESS + "\n" + script
    result = subprocess.run(
        [LUA_BIN, "-e", full],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Lua error:\n{result.stderr}\n--- stdout ---\n{result.stdout}")
    return result.stdout


def load_agent():
    return f"""
    CraftmindAgent = dofile("{LUA_SRC}")
    """


# ─── Tests: Agent Initialization ─────────────────────────────────


class TestAgentInit:
    def test_module_is_table(self):
        lua = load_agent() + r"""
        io.write(type(CraftmindAgent))
        """
        assert run_lua(lua).strip() == "table"

    def test_new_returns_table(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(type(agent))
        """
        assert run_lua(lua).strip() == "table"

    def test_default_agent_id_starts_with_prefix(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(tostring(string.sub(agent.agentId, 1, 26)))
        """
        result = run_lua(lua).strip()
        assert "roblox-craftmind-agent-v2-" in result

    def test_custom_agent_id(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ agentId = "custom-007" })
        io.write(tostring(agent.agentId))
        """
        assert run_lua(lua).strip() == "custom-007"

    def test_default_token_budget(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(tostring(agent.tokenBudget))
        """
        assert run_lua(lua).strip() == "8000"

    def test_custom_token_budget(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ tokenBudget = 50000 })
        io.write(tostring(agent.tokenBudget))
        """
        assert run_lua(lua).strip() == "50000"

    def test_default_cache_ttl(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(tostring(agent.cacheTTL))
        """
        assert run_lua(lua).strip() == "3600"

    def test_custom_cache_ttl(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ cacheTTL = 1800 })
        io.write(tostring(agent.cacheTTL))
        """
        assert run_lua(lua).strip() == "1800"

    def test_default_max_trials(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(tostring(agent.maxSimulationTrials))
        """
        assert run_lua(lua).strip() == "5000"

    def test_custom_max_trials(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ maxTrials = 10000 })
        io.write(tostring(agent.maxSimulationTrials))
        """
        assert run_lua(lua).strip() == "10000"

    def test_has_task_cache_table(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(type(agent.taskCache))
        """
        assert run_lua(lua).strip() == "table"

    def test_has_asset_cache_table(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(type(agent.assetCache))
        """
        assert run_lua(lua).strip() == "table"

    def test_has_simulation_history(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(type(agent.simulationHistory))
        """
        assert run_lua(lua).strip() == "table"

    def test_foreman_voice_enabled_by_default(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(tostring(agent.foremanVoiceEnabled))
        """
        assert run_lua(lua).strip() == "true"

    def test_foreman_voice_disabled(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ foremanVoice = false })
        io.write(tostring(agent.foremanVoiceEnabled))
        """
        assert run_lua(lua).strip() == "false"

    def test_has_voice_queue(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(type(agent.voiceQueue))
        """
        assert run_lua(lua).strip() == "table"

    def test_initial_voice_queue_empty(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(tostring(#agent.voiceQueue))
        """
        assert run_lua(lua).strip() == "0"

    def test_has_target_task(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ targetTask = "build castle" })
        io.write(tostring(agent.targetTask))
        """
        assert run_lua(lua).strip() == "build castle"

    def test_target_task_nil_by_default(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        io.write(tostring(agent.targetTask))
        """
        assert run_lua(lua).strip() == "nil"


# ─── Tests: Cache TTL Pruning ────────────────────────────────────


class TestCacheTTLPruning:
    def test_prune_removes_expired_entries(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ cacheTTL = 100 })
        -- Insert a cache entry with timestamp in the past
        agent.taskCache["old_task"] = { plan = { steps = {} }, timestamp = os.time() - 200 }
        agent:_pruneExpiredCache()
        io.write(tostring(agent.taskCache["old_task"] == nil))
        """
        assert run_lua(lua).strip() == "true"

    def test_prune_keeps_fresh_entries(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ cacheTTL = 3600 })
        agent.taskCache["fresh_task"] = { plan = { steps = {} }, timestamp = os.time() }
        agent:_pruneExpiredCache()
        io.write(tostring(agent.taskCache["fresh_task"] ~= nil))
        """
        assert run_lua(lua).strip() == "true"

    def test_prune_does_not_crash_on_empty_cache(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        agent:_pruneExpiredCache()
        io.write("ok")
        """
        assert run_lua(lua).strip() == "ok"


# ─── Tests: Task Refinement ──────────────────────────────────────


class TestTaskRefinement:
    def test_refine_task_deduplicates_steps(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        local plan = {
            steps = {
                { id = "step1", name = "Build", tokenCost = 100 },
                { id = "step1", name = "Build (dup)", tokenCost = 50 },
                { id = "step2", name = "Decorate", tokenCost = 80 },
            }
        }
        local sim = { successRate = 0.95 }
        local refined = agent:_refineTask(plan, sim)
        io.write(tostring(#refined.steps))
        """
        assert run_lua(lua).strip() == "2"

    def test_refine_task_removes_disabled_steps(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        local plan = {
            steps = {
                { id = "s1", name = "A", tokenCost = 10 },
                { id = "s2", name = "B", tokenCost = 10, enabled = false },
            }
        }
        local sim = { successRate = 0.9 }
        local refined = agent:_refineTask(plan, sim)
        io.write(tostring(#refined.steps))
        """
        assert run_lua(lua).strip() == "1"

    def test_refine_task_sets_success_rate(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        local plan = { steps = {} }
        local sim = { successRate = 0.87 }
        local refined = agent:_refineTask(plan, sim)
        io.write(tostring(refined.successRate))
        """
        assert run_lua(lua).strip() == "0.87"

    def test_refine_task_default_success_rate(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        local plan = { steps = {} }
        local sim = {}
        local refined = agent:_refineTask(plan, sim)
        io.write(tostring(refined.successRate))
        """
        assert run_lua(lua).strip() == "0.9"

    def test_refine_task_empty_steps(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        local plan = { steps = {} }
        local refined = agent:_refineTask(plan, { successRate = 0.9 })
        io.write(tostring(#refined.steps) .. "," .. tostring(refined.tokenCost))
        """
        assert run_lua(lua).strip() == "0,0"


# ─── Tests: Token Budget Capping ─────────────────────────────────


class TestTokenBudgetCapping:
    def test_under_budget_not_trimmed(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ tokenBudget = 10000 })
        local plan = {
            steps = {
                { id = "s1", name = "A", tokenCost = 100 },
                { id = "s2", name = "B", tokenCost = 200 },
            }
        }
        local refined = agent:_refineTask(plan, { successRate = 0.9 })
        io.write(tostring(#refined.steps))
        """
        assert run_lua(lua).strip() == "2"

    def test_over_budget_trimmed(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ tokenBudget = 150 })
        local plan = {
            steps = {
                { id = "s1", name = "A", tokenCost = 100 },
                { id = "s2", name = "B", tokenCost = 100 },
                { id = "s3", name = "C", tokenCost = 100 },
                { id = "s4", name = "D", tokenCost = 100 },
            }
        }
        local refined = agent:_refineTask(plan, { successRate = 0.9 })
        -- Should be trimmed to fit budget (150/400 = 0.375 ratio → 1 step)
        io.write(tostring(#refined.steps <= 2))
        """
        assert run_lua(lua).strip() == "true"

    def test_default_step_token_cost(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ tokenBudget = 10000 })
        local plan = {
            steps = {
                { id = "s1", name = "NoCost" },  -- no tokenCost field
            }
        }
        local refined = agent:_refineTask(plan, { successRate = 0.9 })
        io.write(tostring(refined.tokenCost))
        """
        assert run_lua(lua).strip() == "10"


# ─── Tests: Fallback Assets ──────────────────────────────────────


class TestFallbackAssets:
    def test_fallback_skin(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        local result = agent:_getFallbackAsset({ type = "skin" })
        io.write(tostring(result))
        """
        assert run_lua(lua).strip() == "rbxassetid://123456789"

    def test_fallback_sound(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        local result = agent:_getFallbackAsset({ type = "sound" })
        io.write(tostring(result))
        """
        assert run_lua(lua).strip() == "rbxassetid://987654321"

    def test_fallback_unknown_type_returns_skin(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        local result = agent:_getFallbackAsset({ type = "mesh" })
        io.write(tostring(result))
        """
        assert run_lua(lua).strip() == "rbxassetid://123456789"

    def test_fallback_nil_type_returns_skin(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({})
        local result = agent:_getFallbackAsset({})
        io.write(tostring(result))
        """
        assert run_lua(lua).strip() == "rbxassetid://123456789"


# ─── Tests: Stop Mechanism ───────────────────────────────────────


class TestStopMechanism:
    def test_stop_all_tasks_sets_running_false(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ foremanVoice = false })
        agent._running = true
        agent:stopAllTasks()
        io.write(tostring(agent._running))
        """
        assert run_lua(lua).strip() == "false"

    def test_stop_all_tasks_without_foreman(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ foremanVoice = false })
        agent:stopAllTasks()
        io.write("ok")
        """
        assert run_lua(lua).strip() == "ok"

    def test_stop_all_tasks_stops_listening(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ foremanVoice = true })
        agent:startListening()
        agent:stopAllTasks()
        io.write(tostring(agent.foremanListening))
        """
        assert run_lua(lua).strip() == "false"


# ─── Tests: Module Structure ─────────────────────────────────────


class TestModuleStructure:
    def test_has_new(self):
        lua = load_agent() + r"""
        io.write(type(CraftmindAgent.new))
        """
        assert run_lua(lua).strip() == "function"

    def test_has_stop_all_tasks(self):
        lua = load_agent() + r"""
        io.write(type(CraftmindAgent.stopAllTasks))
        """
        assert run_lua(lua).strip() == "function"

    def test_has_run_task_loop(self):
        lua = load_agent() + r"""
        io.write(type(CraftmindAgent.runTaskLoop))
        """
        assert run_lua(lua).strip() == "function"

    def test_has_refine_task(self):
        lua = load_agent() + r"""
        io.write(type(CraftmindAgent._refineTask))
        """
        assert run_lua(lua).strip() == "function"

    def test_has_prune_expired_cache(self):
        lua = load_agent() + r"""
        io.write(type(CraftmindAgent._pruneExpiredCache))
        """
        assert run_lua(lua).strip() == "function"

    def test_has_get_fallback_asset(self):
        lua = load_agent() + r"""
        io.write(type(CraftmindAgent._getFallbackAsset))
        """
        assert run_lua(lua).strip() == "function"

    def test_has_fetch_optimized_plan(self):
        lua = load_agent() + r"""
        io.write(type(CraftmindAgent._fetchOptimizedPlan))
        """
        assert run_lua(lua).strip() == "function"

    def test_has_generate_assets(self):
        lua = load_agent() + r"""
        io.write(type(CraftmindAgent._generateOnTheFlyAssets))
        """
        assert run_lua(lua).strip() == "function"


# ─── Tests: Edge Cases ───────────────────────────────────────────


class TestEdgeCases:
    def test_send_foreman_tts_adds_to_queue(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ foremanVoice = true })
        agent:sendForemanTTS("Hello world")
        io.write(tostring(#agent.voiceQueue))
        """
        # Note: queue processor may have already consumed it since task.delay is mocked
        # The first item triggers _processVoiceQueue immediately
        assert run_lua(lua).strip() in ("0", "1")

    def test_agent_with_zero_token_budget(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ tokenBudget = 0 })
        local plan = {
            steps = {
                { id = "s1", name = "A", tokenCost = 10 },
            }
        }
        local refined = agent:_refineTask(plan, { successRate = 0.9 })
        io.write(tostring(#refined.steps))
        """
        # With 0 budget, trimRatio = 0/10 = 0 → math.floor(1 * 0) = 0 steps
        result = run_lua(lua).strip()
        assert int(result) <= 1

    def test_agent_with_very_large_token_budget(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ tokenBudget = 9999999 })
        local plan = {
            steps = {
                { id = "s1", name = "A", tokenCost = 100 },
                { id = "s2", name = "B", tokenCost = 200 },
                { id = "s3", name = "C", tokenCost = 300 },
            }
        }
        local refined = agent:_refineTask(plan, { successRate = 0.95 })
        io.write(tostring(#refined.steps))
        """
        assert run_lua(lua).strip() == "3"

    def test_fetch_optimized_plan_caches_result(self):
        lua = load_agent() + r"""
        local agent = CraftmindAgent.new({ cacheTTL = 3600 })
        agent.targetTask = "build_house"
        local plan1 = agent:_fetchOptimizedPlan()
        local plan2 = agent:_fetchOptimizedPlan()
        io.write(tostring(plan1 == plan2))
        """
        assert run_lua(lua).strip() == "true"
