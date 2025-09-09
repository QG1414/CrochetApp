import os
from enum import Enum
import shutil
from AppScripts.helper import *

class SaveSystem:

    current_project = ""

    def __init__(self):
        self.save_file_name = "\\ProjectSave.txt"
        self.base_directory = "AppScripts\\SavedProjects\\"
        self.image_name = "savedInside.png"
        self.image_parts = "\\tmpCache\\"

    def save_image(self, saveFolderName : str, image):
        direct = resource_path(self.base_directory + saveFolderName)
        print(direct)

        if not os.path.isdir(direct):
            os.mkdir(direct)

        image.save(direct + "\\" + self.image_name)
    
    def create_save_folder(self):
        direct = resource_path(self.base_directory)

        if os.path.isdir(direct):
            return
        
        os.mkdir(direct)

    
    def save_image_part(self, saveFolderName : str, saveImageName : str, image):
        direct = resource_path(self.base_directory + saveFolderName + self.image_parts)

        if not os.path.isdir(direct):
            os.mkdir(direct)

        image.save(resource_path(direct + saveImageName))
    
    def get_full_path(self, saveFolderName : str, elementName : str):
        direct = resource_path(self.base_directory + saveFolderName)

        if not os.path.isdir(direct):
            return None
        
        return resource_path(direct + "\\" + elementName)
    

    def get_all_paths(self):
         return [resource_path(self.base_directory + one_path) for one_path in os.listdir(resource_path(self.base_directory))]

    def check_if_directory_exists(self, saveFolderName : str):
         return os.path.isdir(resource_path(self.base_directory + saveFolderName))
         

    def save_data(self, saveFolderName : str, data:dict ):
            direct = self.base_directory + saveFolderName

            if not os.path.isdir(resource_path(direct)):
                os.mkdir(resource_path(direct))

            with open(resource_path(direct + self.save_file_name), "w") as file:
                data_to_save = f"""{data[DataNames.ROWS]}
{data[DataNames.COLS]}
{data[DataNames.CURR_ROW]}
{data[DataNames.DIRECT]}
{data[DataNames.COUNTER]}
"""
                
                file.write(data_to_save)

    def del_save(self, saveFolderName : str):
         if not self.check_if_directory_exists(saveFolderName):
              return
         
         direct = resource_path(self.base_directory + saveFolderName)
         shutil.rmtree(direct)


    def load_data(self, saveFolderName : str):
        if not self.check_if_directory_exists(saveFolderName):
            return
        
        direct = resource_path(self.base_directory + saveFolderName + self.save_file_name)
        data_keys = [DataNames.ROWS, DataNames.COLS, DataNames.CURR_ROW, DataNames.DIRECT, DataNames.COUNTER]
        loaded_data = {}
        with open(direct, "r") as readSave:
            for index, ld in enumerate(readSave.readlines()):
                loaded_data.setdefault(data_keys[index], int(ld))
        return loaded_data


class DataNames(Enum):
     ROWS = "rows"
     COLS = "cols"
     CURR_ROW = "currentRow"
     DIRECT = "directory"
     COUNTER = "counter"