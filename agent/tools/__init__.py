from agent.tools.file_manager import (
    list_workspace_files,
    read_file,
    create_or_update_file,
    delete_file,
    append_to_file,
)
from agent.tools.system_monitor import check_system_resources
from agent.tools.web_search import web_search, scrape_url

ALL_TOOLS = [
    list_workspace_files,
    read_file,
    create_or_update_file,
    delete_file,
    append_to_file,
    check_system_resources,
    web_search,
    scrape_url,
]
