import os
import pytest

@pytest.fixture(scope='session', autouse=True)
def isolated_runtime(tmp_path_factory):
    previous=os.environ.get('GENOMA_RUNTIME_DIR')
    os.environ['GENOMA_RUNTIME_DIR']=str(tmp_path_factory.mktemp('runtime'))
    os.environ['LLM_PROVIDER']='mock'
    yield
    if previous is None: os.environ.pop('GENOMA_RUNTIME_DIR',None)
    else: os.environ['GENOMA_RUNTIME_DIR']=previous
