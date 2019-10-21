#!/usr/bin/env sh
set -e
if [ -z "$1" ]; then
    echo "Please supply instance name."
    curl -X POST --data-urlencode "payload={\"text\":\"Please supply instance name. S3 backup is cancelled.\"}" $2
    exit 1
fi

workdir=.conda-export-to-zip
zipfile=${1:+$1@}conda-env.zip
conda_flag=0

if [ -f /opt/anaconda3/etc/profile.d/conda.sh ]; then
  source /opt/anaconda3/etc/profile.d/conda.sh
elif [ -f $HOME/anaconda3/etc/profile.d/conda.sh ]; then
  source $HOME/anaconda3/etc/profile.d/conda.sh
elif [ -f $HOME/miniconda3/etc/profile.d/conda.sh ]; then
  source $HOME/miniconda3/etc/profile.d/conda.sh
else
  echo 'conda is no detected.'
  curl -X POST --data-urlencode "payload={\"text\":\"Conda env is not detected.\"}" $2
  conda_flag=1
fi
envs=$(conda info -e | awk '/^[^#]/ { print $1 }')
if [ ${conda_flag} = 0 ]; then
  mkdir -p ${workdir}
  for env in ${envs}; do
      echo ${env}.yml
      conda env export -n ${env} > ${workdir}/${env}.yml
      files=${files:+$files }${workdir}/${env}.yml
  done

  zip -j ${zipfile} ${files}
  aws s3 cp --storage-class ONEZONE_IA ${zipfile} s3://image-zip/home/${zipfile}

  rm -rf ${workdir} ${zipfile}
fi
exit 0