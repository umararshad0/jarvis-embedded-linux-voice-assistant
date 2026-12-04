import config


def test_audio_sample_rates_are_valid():
    assert config.CAPTURE_RATE > 0
    assert config.MODEL_RATE > 0
    assert config.CAPTURE_RATE >= config.MODEL_RATE


def test_audio_configuration_is_valid():
    assert config.CAPTURE_BLOCK > 0
    assert config.FRAME_SIZE > 0
    assert config.DEVICE >= 0


def test_audio_thresholds_are_valid():
    assert 0 < config.THRESHOLD <= 1
    assert config.GAIN > 0
    assert config.COOLDOWN_SECONDS >= 0


def test_recording_configuration_is_valid():
    assert config.MAX_COMMAND_SECONDS > 0
    assert config.SILENCE_SECONDS > 0
    assert config.MIN_COMMAND_SECONDS > 0
    assert config.MIN_COMMAND_SECONDS <= config.MAX_COMMAND_SECONDS


def test_preroll_configuration_is_valid():
    assert config.PRE_ROLL_SECONDS >= 0


def test_whisper_paths_are_configured():
    assert config.WHISPER_CLI
    assert config.WHISPER_MODEL


def test_wake_word_model_path_is_configured():
    assert config.MODEL_PATH
