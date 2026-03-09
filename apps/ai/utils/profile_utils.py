import os


if os.environ.get('ENVIRONMENT') == 'dev':
    from memory_profiler import profile
else:
    def profile(func):
        return func