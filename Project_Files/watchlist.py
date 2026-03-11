from Project_Files.Support_Libraries.auth_breeze_connect import Connect_Breeze
import Project_Files.Support_Libraries.glob_var as var
var.breeze = Connect_Breeze.new_login(var.breeze)