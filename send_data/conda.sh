#!/usr/bin/env sh
set -e
if [ -z "$1" ]; then
    echo "Please supply instance name."
    exit 1
fi

workdir=.conda-export-to-zip
zipfile=${1:+$1@}conda-env.zip

envs=$(conda info -e | awk '/^[^#]/ { print $1 }')

mkdir -p ${workdir}
for env in ${envs}; do
    echo ${env}.yml
    conda env export -n ${env} > ${workdir}/${env}.yml
    files=${files:+$files }${workdir}/${env}.yml
done

zip -j ${zipfile} ${files}
aws s3 cp --storage-class ONEZONE_IA ${zipfile} s3://image-zip/${zipfile}

rm -rf ${workdir} ${zipfile}
