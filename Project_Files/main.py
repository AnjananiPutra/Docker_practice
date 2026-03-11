import Project_Files.Support_Libraries.glob_var as var
from Project_Files.Support_Libraries.auth_breeze_connect import Connect_Breeze
import Project_Files.Helper_Func.create_folders as folder
import Project_Files.Support_Libraries.Display as dashboard
def main():

    # create the necessary folders
    folder.create_folders()

    #---------------Log in to the app-------------------------#
    var.breeze = Connect_Breeze.new_login(var.breeze)
    var.breeze.on_ticks = Ticks.importer(Global.ticks_queue)

    # declaration of Front end app variable
    var.app = dashboard.built_dashboard()

    return
