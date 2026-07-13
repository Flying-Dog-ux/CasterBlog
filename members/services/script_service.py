import traceback

from ..parser.parser import StoryParser


class ScriptCompiler:

    @classmethod
    def compile(cls, script):

        try:

            parser = StoryParser(
                script.script_file.path
            )

            ast, _traceback = parser.parse()

            script.compiled_json = ast

            script.is_parsed_successfully = True

            if _traceback:
                script.parsed_log = _traceback
            else:
                script.parsed_log = "解析成功"

        except Exception:

            script.is_parsed_successfully = False

            script.parsed_log = traceback.format_exc()

        script._skip_parse = True
        script.save(
            update_fields=[
                "compiled_json",
                "is_parsed_successfully",
                "parsed_log",
            ]
        )