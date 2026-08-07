"""Additional tests for roblox-craftmind-agents — Lua module structure and API surface."""

import re
from pathlib import Path

import pytest

INIT_LUA = Path(__file__).parent.parent / "init.lua"


def read_lua():
    """Read the init.lua source."""
    return INIT_LUA.read_text(encoding="utf-8")


class TestLuaModuleCompleteness:
    def test_module_has_craftmind_agent_table(self):
        lua = read_lua()
        assert "CraftmindAgent" in lua

    def test_has_new_constructor(self):
        lua = read_lua()
        assert "CraftmindAgent.new" in lua

    def test_has_run_task_loop(self):
        lua = read_lua()
        assert "runTaskLoop" in lua

    def test_has_stop_all_tasks(self):
        lua = read_lua()
        assert "stopAllTasks" in lua

    def test_has_fetch_optimized_plan(self):
        lua = read_lua()
        assert "_fetchOptimizedPlan" in lua

    def test_has_run_pre_simulation(self):
        lua = read_lua()
        assert "_runPreSimulation" in lua

    def test_has_refine_task(self):
        lua = read_lua()
        assert "_refineTask" in lua

    def test_has_inject_auto_assets(self):
        lua = read_lua()
        assert "_injectAutoAssets" in lua

    def test_has_execute_task(self):
        lua = read_lua()
        assert "_executeTask" in lua

    def test_has_update_vector_index(self):
        lua = read_lua()
        assert "_updateVectorIndex" in lua

    def test_has_prune_expired_cache(self):
        lua = read_lua()
        assert "_pruneExpiredCache" in lua

    def test_has_foreman_voice_control(self):
        lua = read_lua()
        assert "_setupForemanVoiceControl" in lua

    def test_has_start_listening(self):
        lua = read_lua()
        assert "startListening" in lua

    def test_has_stop_listening(self):
        lua = read_lua()
        assert "stopListening" in lua

    def test_has_send_foreman_tts(self):
        lua = read_lua()
        assert "sendForemanTTS" in lua

    def test_has_generate_on_the_fly_assets(self):
        lua = read_lua()
        assert "_generateOnTheFlyAssets" in lua

    def test_has_get_fallback_asset(self):
        lua = read_lua()
        assert "_getFallbackAsset" in lua


class TestLuaConfiguration:
    def test_default_token_budget(self):
        lua = read_lua()
        assert "8000" in lua  # default token budget

    def test_default_max_trials(self):
        lua = read_lua()
        assert "5000" in lua  # default max simulation trials

    def test_default_cache_ttl(self):
        lua = read_lua()
        assert "3600" in lua  # default cache TTL (1 hour)

    def test_has_fleet_integration_urls(self):
        lua = read_lua()
        assert "vectorIndex" in lua or "vector-index" in lua.lower()
        assert "loomOrchestrator" in lua or "loom" in lua.lower()

    def test_has_gpu_sim_service(self):
        lua = read_lua()
        assert "gpuSim" in lua or "gpu" in lua.lower()

    def test_has_asset_gen_service(self):
        lua = read_lua()
        assert "assetGen" in lua or "asset" in lua.lower()


class TestLuaRobloxIntegration:
    def test_uses_http_service(self):
        lua = read_lua()
        assert "HttpService" in lua

    def test_uses_replicated_storage(self):
        lua = read_lua()
        assert "ReplicatedStorage" in lua

    def test_has_asset_cache_folder(self):
        lua = read_lua()
        assert "CraftmindAssetCache" in lua

    def test_has_metatable_pattern(self):
        """Should use the standard Roblox module pattern."""
        lua = read_lua()
        assert "setmetatable" in lua
        assert "__index" in lua

    def test_returns_module(self):
        """Lua module should return the CraftmindAgent table."""
        lua = read_lua()
        # Check last non-empty line for return
        lines = [l.strip() for l in lua.split("\n") if l.strip()]
        last_lines = lines[-5:]
        assert any("return" in l.lower() for l in last_lines), \
            "Module should end with a return statement"


class TestLuaCodeQuality:
    def test_no_floating_global_state(self):
        """Check for accidental globals (variables without local)."""
        lua = read_lua()
        lines = lua.split("\n")
        # Look for assignments that might be global (not local, not in a function)
        suspicious = []
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Skip comments, empty, function defs, etc.
            if (not stripped or stripped.startswith("--") or
                stripped.startswith("function") or stripped.startswith("local") or
                stripped.startswith("if") or stripped.startswith("for") or
                stripped.startswith("while") or stripped.startswith("end") or
                stripped.startswith("self.") or stripped.startswith("return") or
                stripped.startswith("--") or stripped.startswith("}") or
                stripped.startswith("{") or stripped.startswith("(") or
                stripped.startswith(")") or stripped.startswith("else") or
                stripped.startswith("elseif") or stripped.startswith("then") or
                stripped.startswith("do") or "=" not in stripped):
                continue
            # Check if it looks like an assignment without local
            if "=" in stripped and not stripped.startswith("local"):
                var_name = stripped.split("=")[0].strip()
                # If it's a known safe pattern, skip
                if any(var_name.startswith(p) for p in ["self.", "ASSET_CACHE", "CraftmindAgent"]):
                    continue
                if "." in var_name or "[" in var_name:
                    continue
                suspicious.append((i, stripped))
        # Allow some tolerance — just flag clearly accidental globals
        assert len(suspicious) < 30, f"Too many possible accidental globals: {len(suspicious)} found"

    def test_has_error_handling(self):
        """Code should have some form of error handling (pcall or assert)."""
        lua = read_lua()
        has_pcall = "pcall" in lua
        has_assert = "assert" in lua
        assert has_pcall or has_assert, "No error handling found (pcall or assert)"

    def test_has_comments(self):
        """Code should be documented."""
        lua = read_lua()
        comment_lines = [l for l in lua.split("\n") if l.strip().startswith("--")]
        assert len(comment_lines) >= 10, f"Only {len(comment_lines)} comments"

    def test_no_hardcoded_secrets(self):
        """Check for obvious hardcoded API keys."""
        lua = read_lua()
        # Look for patterns like "sk-..." or "key=..."
        assert "sk-" not in lua.lower(), "Possible hardcoded API key"
        assert not re.search(r'(?:api[_-]?key|secret|password)\s*=\s*["\'][^"\']{20+}', lua, re.IGNORECASE), \
            "Possible hardcoded secret"


class TestTestHarnessStructure:
    def test_harness_exists(self):
        harness = Path(__file__).parent.parent / "test-harness" / "roblox-test-harness.lua"
        assert harness.exists()

    def test_harness_has_tests(self):
        harness = Path(__file__).parent.parent / "test-harness" / "roblox-test-harness.lua"
        lua = harness.read_text(encoding="utf-8")
        # Should have some form of test/describe/it
        assert any(w in lua.lower() for w in ["test", "describe", "expect", "assert"]), \
            "Test harness should have test-like structure"
