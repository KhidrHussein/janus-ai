"""Tests for the hybrid translator."""
import pytest
from pathlib import Path
from unittest.mock import Mock, patch

from janus.agents.hybrid_translator import HybridTranslator, TranslationConfig
from janus.orchestrator.contracts import TranslationStatus


def test_hybrid_translator_initialization():
    """Test that the hybrid translator initializes correctly."""
    config = TranslationConfig(
        use_llm=True,
        use_templates=True,
        use_rules=True,
        llm_model="gpt-4",
        temperature=0.2,
        max_retries=3
    )
    translator = HybridTranslator(config=config)
    
    assert translator.config.use_llm is True
    assert translator.config.use_templates is True
    assert translator.config.use_rules is True
    assert translator.config.llm_model == "gpt-4"
    assert translator.config.temperature == 0.2
    assert translator.config.max_retries == 3


def test_default_config():
    """Test that the default configuration is created correctly."""
    config = TranslationConfig.default()
    assert config.use_llm is True
    assert config.use_templates is True
    assert config.use_rules is True


@patch('janus.agents.translator_rule.generate_java')
def test_rule_based_translation_success(mock_generate_java):
    """Test successful rule-based translation."""
    # Setup
    mock_generate_java.return_value = "public class Test {}"
    translator = HybridTranslator()
    test_file = Path("test.cbl")
    
    # Execute
    result = translator._rule_based_translate(test_file, {})
    
    # Verify
    assert result.status == TranslationStatus.success
    assert result.java_code == "public class Test {}"
    assert result.confidence_score == 0.8
    mock_generate_java.assert_called_once_with(test_file, Path("/tmp"))


@patch('janus.agents.translator_rule.generate_java')
def test_rule_based_translation_failure(mock_generate_java):
    """Test that rule-based translation handles exceptions."""
    # Setup
    mock_generate_java.side_effect = Exception("Test error")
    translator = HybridTranslator()
    test_file = Path("test.cbl")
    
    # Execute and verify exception is raised
    with pytest.raises(Exception, match="Test error"):
        translator._rule_based_translate(test_file, {})


def test_template_based_translation_not_implemented():
    """Test that template-based translation is not implemented."""
    translator = HybridTranslator()
    with pytest.raises(NotImplementedError):
        translator._template_based_translate(Path("test.cbl"), {})


def test_llm_based_translation_not_implemented():
    """Test that LLM-based translation is not implemented."""
    translator = HybridTranslator()
    with pytest.raises(NotImplementedError):
        translator._llm_based_translate(Path("test.cbl"), {})


@patch('janus.agents.hybrid_translator.HybridTranslator._rule_based_translate')
def test_translate_rule_based_success(mock_rule_translate):
    """Test that translate() uses rule-based translation when successful."""
    # Setup
    mock_result = Mock()
    mock_result.status = TranslationStatus.success
    mock_result.confidence_score = 0.9
    mock_rule_translate.return_value = mock_result
    
    translator = HybridTranslator()
    test_file = Path("test.cbl")
    
    # Execute
    result = translator.translate(test_file, {})
    
    # Verify
    assert result == mock_result
    mock_rule_translate.assert_called_once_with(test_file, {})


@patch('janus.agents.hybrid_translator.HybridTranslator._template_based_translate')
@patch('janus.agents.hybrid_translator.HybridTranslator._rule_based_translate')
def test_translate_falls_back_to_templates(mock_rule_translate, mock_template_translate):
    """Test that translate() falls back to templates when rules fail."""
    # Setup - rule-based fails
    mock_rule_result = Mock()
    mock_rule_result.status = TranslationStatus.fail
    mock_rule_translate.return_value = mock_rule_result
    
    # Template-based succeeds
    mock_template_result = Mock()
    mock_template_result.status = TranslationStatus.success
    mock_template_result.confidence_score = 0.95
    mock_template_translate.return_value = mock_template_result
    
    translator = HybridTranslator()
    test_file = Path("test.cbl")
    
    # Execute
    result = translator.translate(test_file, {})
    
    # Verify
    assert result == mock_template_result
    mock_rule_translate.assert_called_once()
    mock_template_translate.assert_called_once()


@patch('janus.agents.hybrid_translator.HybridTranslator._llm_based_translate')
@patch('janus.agents.hybrid_translator.HybridTranslator._template_based_translate')
@patch('janus.agents.hybrid_translator.HybridTranslator._rule_based_translate')
def test_translate_falls_back_to_llm(mock_rule_translate, mock_template_translate, mock_llm_translate):
    """Test that translate() falls back to LLM when templates fail."""
    # Setup - rule-based and template-based fail
    mock_rule_result = Mock()
    mock_rule_result.status = TranslationStatus.fail
    mock_rule_translate.return_value = mock_rule_result
    
    mock_template_result = Mock()
    mock_template_result.status = TranslationStatus.fail
    mock_template_translate.return_value = mock_template_result
    
    # LLM succeeds
    mock_llm_result = Mock()
    mock_llm_result.status = TranslationStatus.success
    mock_llm_result.confidence_score = 0.85
    mock_llm_translate.return_value = mock_llm_result
    
    translator = HybridTranslator()
    test_file = Path("test.cbl")
    
    # Execute
    result = translator.translate(test_file, {})
    
    # Verify
    assert result == mock_llm_result
    mock_rule_translate.assert_called_once()
    mock_template_translate.assert_called_once()
    mock_llm_translate.assert_called_once()


def test_translate_all_strategies_fail():
    """Test that translate() handles complete failure gracefully."""
    translator = HybridTranslator(TranslationConfig(use_llm=False, use_templates=False, use_rules=False))
    test_file = Path("test.cbl")
    
    # Execute
    result = translator.translate(test_file, {})
    
    # Verify
    assert result.status == TranslationStatus.fail
    assert result.confidence_score == 0.0
    assert result.java_code == ""
    assert len(result.log) > 0
