from PyInstaller.utils.hooks import collect_submodules, collect_data_files

hiddenimports = collect_submodules('undetected_chromedriver')
datas = collect_data_files('undetected_chromedriver')
